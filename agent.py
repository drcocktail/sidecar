# agent.py

import os
import json
import logging
from google import genai
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict, Any
from playwright.sync_api import Page
from dotenv import load_dotenv
import tools
import prompts

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

class AgentState(TypedDict):
    page: Page
    objective: str
    tracking_number: str
    html_content: str
    plan: List[Dict[str, Any]]
    executed_plan: List[str]
    final_data: Dict[str, Any]

class Agent:
    def __init__(self):
        self.client = client
        workflow = StateGraph(AgentState)

        workflow.add_node("loader", self._loader_node)
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("executor", self._executor_node)
        workflow.add_node("results_parser", self._results_parser_node)

        workflow.set_entry_point("loader")
        workflow.add_edge("loader", "planner")
        workflow.add_conditional_edges(
            "planner",
            self._should_execute,
            {"execute": "executor", "parse_results": "results_parser"}
        )
        workflow.add_conditional_edges(
            "executor",
            self._plan_is_complete,
            {
                "parse_results": "results_parser",
                "executor": "executor",
                "end": END
            }
        )
        workflow.add_edge("results_parser", END)

        self.graph = workflow.compile()

    def _loader_node(self, state: AgentState):
        logging.info("--- Loading page HTML ---")
        try:
            html_content = state["page"].content()
            return {"html_content": html_content}
        except Exception as e:
            logging.error(f"Failed to load HTML: {e}", exc_info=True)
            return {"html_content": ""}

    def _planner_node(self, state: AgentState):
        logging.info("--- Planning a new execution path based on full HTML ---")
        if not state["html_content"]:
            logging.error("Planner called with no HTML content.")
            return {"plan": []}

        prompt = prompts.HTML_PLANNER_PROMPT.format(
            objective=state["objective"],
            tracking_number=state["tracking_number"],
            html_content=state["html_content"]
        )
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash-preview-05-20',
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            plan_data = json.loads(response.text)
            return {"plan": plan_data.get("plan", [])}
        except Exception as e:
            logging.error(f"Planner failed to generate a plan: {e}", exc_info=True)
            return {"plan": []}

    def _executor_node(self, state: AgentState):
        if not state.get("plan"):
            logging.error("Executor called with no plan.")
            return {"executed_plan": state.get("executed_plan", []) + ["No plan to execute."]}

        action = state["plan"][0]
        remaining_plan = state["plan"][1:]
        
        tool = action.get("tool")
        args = action.get("args", {})
        
        # --- Selector Correction ---
        # The LLM sometimes generates invalid ':contains' selectors.
        # This corrects them to the valid ':has-text' on the fly.
        if "selector" in args:
            original_selector = args["selector"]
            if ":contains(" in original_selector:
                corrected_selector = original_selector.replace(":contains(", ":has-text(")
                args["selector"] = corrected_selector
                logging.info(f"Corrected selector: from '{original_selector}' to '{corrected_selector}'")

        logging.info(f"--- Executing: {tool} with args {args} ---")
        
        try:
            if tool == "type":
                selector = args["selector"]
                # Wait for the element to be visible before typing
                state["page"].wait_for_selector(selector, state="visible", timeout=30000)
                element = state["page"].query_selector(selector)
                if not element:
                    raise ValueError(f"Could not find element with selector: {selector}")
                element.fill(state["tracking_number"])
                logging.info(f"Waiting for 10 seconds after typing...")
                state["page"].wait_for_timeout(10000)
            elif tool == "click":
                selector = args["selector"]
                # Wait for the element to be visible before clicking
                state["page"].wait_for_selector(selector, state="visible", timeout=30000)
                element = state["page"].query_selector(selector)
                if not element:
                    raise ValueError(f"Could not find element with selector: {selector}")
                element.click(force=True)
                logging.info("Waiting for 10 seconds after click...")
                state["page"].wait_for_timeout(10000)
            elif tool == "extract":
                logging.info("Next action is 'extract'. Moving to parser.")
                return {
                    "plan": remaining_plan,
                    "executed_plan": state.get("executed_plan", []) + [f"Action: {tool}"]
                }
            else:
                raise ValueError(f"Unknown tool in plan: {tool}")
            status = "success"
        except Exception as e:
            logging.error(f"Execution failed for {tool}: {e}", exc_info=True)
            status = f"failure: {e}"

        return {
            "plan": remaining_plan,
            "executed_plan": state.get("executed_plan", []) + [f"Action: {tool}, Status: {status}"]
        }

    def _results_parser_node(self, state: AgentState):
        logging.info("--- Extracting final data from the page ---")
        try:
            page_content = tools.get_page_content_summary(state["page"])
            prompt = prompts.EXTRACTION_PROMPT.format(
                objective=state["objective"], page_content=page_content
            )
            logging.info("Sending final page content to LLM for extraction. This may take a moment...")
            response = self.client.models.generate_content(
                model='gemini-2.5-flash-preview-05-20',
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            final_data = json.loads(response.text)
            logging.info(f"✅ Successfully extracted final data: {json.dumps(final_data, indent=2)}")
            return {"final_data": final_data}
        except Exception as e:
            logging.error(f"Parser failed: {e}", exc_info=True)
            return {"final_data": {"error": f"Failed to parse final data: {e}"}}

    def _should_execute(self, state: AgentState):
        if state.get("plan"):
            return "execute"
        return "parse_results"

    def _plan_is_complete(self, state: AgentState):
        if not state.get("plan"):
            logging.info("Execution plan is complete.")
            return "parse_results"
        if state["plan"] and state["plan"][0].get("tool") == "extract":
            logging.info("Next action is 'extract'. Moving to parser.")
            return "parse_results"
        last_execution = state.get("executed_plan", [])[-1]
        if "failure" in last_execution:
            logging.error("Execution failed. Ending run.")
            return "end"
        return "executor"

    def run(self, page: Page, objective: str):
        logging.info(f"🚀 Starting agent for objective: {objective} on page {page.url}")
        
        # --- Add Network Logging ---
        def log_request(request):
            if "hmm21.com" in request.url:
                logging.info(f"==> REQUEST: {request.method} {request.url}")

        def log_response(response):
            if "hmm21.com" in response.url:
                logging.info(f"<== RESPONSE: {response.status} {response.url}")

        page.on("request", log_request)
        page.on("response", log_response)

        tracking_number = self._extract_tracking_number(objective)
        if not tracking_number:
            return {"error": "Could not extract a valid tracking number from the objective."}
        
        initial_state = AgentState(
            page=page,
            objective=objective,
            tracking_number=tracking_number,
            html_content="",
            plan=[],
            executed_plan=[],
            final_data={}
        )
        
        try:
            result_state = self.graph.invoke(initial_state, {"recursion_limit": 50})
        finally:
            page.remove_listener("request", log_request)
            page.remove_listener("response", log_response)

        final_data = result_state.get("final_data", {})
        if not final_data or final_data.get("error"):
            logging.error("Agent run failed to produce a result.")
            return {"error": "Agent failed to complete the objective."}
            
        logging.info("✅ Agent finished successfully.")
        return final_data

    def _extract_tracking_number(self, objective: str) -> str:
        import re
        patterns = [r'\b[A-Z]{4}\d{8}\b', r'\b[A-Z]{3}\d{8}\b', r'\b[A-Z]{4}\d{7}\b', r'\b[A-Z0-9]{10,15}\b']
        for pattern in patterns:
            match = re.search(pattern, objective.upper())
            if match:
                logging.info(f"Extracted tracking number: {match.group()}")
                return match.group()
        logging.warning("No tracking number found in objective.")
        return ""

def create_agent():
    return Agent()
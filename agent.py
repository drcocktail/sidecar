# agent.py

import os
import json
import logging
import time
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

        # Add random delay to appear more human-like
        import random
        delay = random.uniform(1, 3)  # 1-3 second random delay
        state["page"].wait_for_timeout(int(delay * 1000))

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
                logging.info(f"Waiting for 3 seconds after typing...")
                state["page"].wait_for_timeout(3000)
            elif tool == "click":
                selector = args["selector"]
                # Wait for the element to be visible before clicking
                state["page"].wait_for_selector(selector, state="visible", timeout=30000)
                element = state["page"].query_selector(selector)
                if not element:
                    raise ValueError(f"Could not find element with selector: {selector}")
                element.click(force=True)
                logging.info("Waiting for 3 seconds after click...")
                state["page"].wait_for_timeout(3000)
                
                # Special handling for search button click - wait for results page to load
                if "tracktace button" in selector or "gotoTrkNTrc" in selector:
                    logging.info("Search button clicked - implementing advanced results page handling...")
                    
                    # Set up response interception to handle redirects more gracefully
                    def handle_response(response):
                        if "search/index.do" in response.url:
                            logging.info(f"Intercepted search response: {response.status} {response.url}")
                    
                    state["page"].on("response", handle_response)
                    
                    try:
                        # Wait for the navigation to complete with multiple strategies
                        logging.info("Strategy 1: Waiting for navigation...")
                        state["page"].wait_for_load_state("domcontentloaded", timeout=30000)
                        
                        current_url = state["page"].url
                        logging.info(f"Current URL after search: {current_url}")
                        
                        # Strategy 2: If we're still on the original page, wait longer
                        if "search/index.do" not in current_url:
                            logging.info("Strategy 2: Still on original page, waiting for redirect...")
                            state["page"].wait_for_url("**/search/index.do**", timeout=30000)
                            current_url = state["page"].url
                            logging.info(f"Redirected to: {current_url}")
                        
                        # Strategy 3: Handle HTTP/HTTPS issues
                        if current_url.startswith("http://"):
                            logging.info("Strategy 3: Converting HTTP to HTTPS...")
                            https_url = current_url.replace("http://", "https://")
                            logging.info(f"Attempting HTTPS: {https_url}")
                            try:
                                state["page"].goto(https_url, wait_until="domcontentloaded", timeout=30000)
                                logging.info("✅ HTTPS conversion successful")
                            except Exception as https_error:
                                logging.info(f"HTTPS failed, trying original HTTP: {https_error}")
                                # Go back to the HTTP version
                                state["page"].goto(current_url, wait_until="domcontentloaded", timeout=30000)
                        
                        # Strategy 4: Wait for actual content to load
                        logging.info("Strategy 4: Waiting for content to stabilize...")
                        state["page"].wait_for_timeout(8000)
                        
                        # Strategy 5: Check if page is actually loaded with content
                        try:
                            page_title = state["page"].title()
                            logging.info(f"Results page title: '{page_title}'")
                        except:
                            logging.warning("Could not get page title - page might be unstable")
                        
                        logging.info("✅ Results page handling complete")
                        
                    except Exception as e:
                        logging.warning(f"Results page handling failed: {e}")
                        logging.info("Continuing with extraction attempt...")
                    finally:
                        try:
                            state["page"].remove_listener("response", handle_response)
                        except:
                            pass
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
        
        # Try multiple extraction strategies
        for strategy in range(1, 4):
            try:
                logging.info(f"🔍 Extraction Strategy {strategy}/3")
                
                # Get current URL and basic page info
                try:
                    current_url = state["page"].url
                    logging.info(f"Current page URL: {current_url}")
                except Exception as url_error:
                    logging.warning(f"Could not get current URL: {url_error}")
                    current_url = "unknown"
                
                # Strategy-specific handling
                if strategy == 1:
                    logging.info("Strategy 1: Direct content extraction")
                    page_content = tools.get_page_content_summary(state["page"])
                    
                elif strategy == 2:
                    logging.info("Strategy 2: Screenshot + content extraction")
                    try:
                        state["page"].screenshot(path=f"logs/results_strategy2_{int(time.time())}.png")
                        logging.info("Screenshot saved for strategy 2")
                    except:
                        pass
                    
                    # Try to get raw HTML instead
                    try:
                        raw_html = state["page"].content()
                        if len(raw_html) > 1000:  # If we have substantial content
                            page_content = f"Raw HTML Content (length: {len(raw_html)}):\n{raw_html[:3000]}..."
                        else:
                            page_content = tools.get_page_content_summary(state["page"])
                    except:
                        page_content = "Could not extract page content"
                        
                elif strategy == 3:
                    logging.info("Strategy 3: Force reload and extract")
                    try:
                        # Try one more reload with a different approach
                        state["page"].goto(current_url, wait_until="networkidle", timeout=20000)
                        state["page"].wait_for_timeout(3000)
                        page_content = tools.get_page_content_summary(state["page"])
                    except Exception as reload_error:
                        logging.warning(f"Reload failed in strategy 3: {reload_error}")
                        # Try to work with whatever we have
                        try:
                            page_content = state["page"].evaluate("() => document.body.innerText || 'No content'")
                        except:
                            page_content = "No content could be extracted"
                
                # Log what we extracted
                logging.info(f"Strategy {strategy} content preview (first 300 chars): {page_content[:300]}")
                
                # If we have meaningful content, try to extract
                if len(page_content.strip()) > 50:  # At least some meaningful content
                    prompt = prompts.EXTRACTION_PROMPT.format(
                        objective=state["objective"], page_content=page_content
                    )
                    logging.info(f"Strategy {strategy}: Sending to LLM for extraction...")
                    response = self.client.models.generate_content(
                        model='gemini-2.5-flash-preview-05-20',
                        contents=prompt,
                        config={"response_mime_type": "application/json"}
                    )
                    final_data = json.loads(response.text)
                    logging.info(f"✅ Strategy {strategy} successful! Extracted: {json.dumps(final_data, indent=2)}")
                    return {"final_data": final_data}
                else:
                    logging.warning(f"Strategy {strategy} failed - insufficient content: {len(page_content)} chars")
                    
            except Exception as e:
                logging.warning(f"Strategy {strategy} failed: {e}")
                if strategy == 3:  # Last strategy
                    logging.error(f"All extraction strategies failed: {e}", exc_info=True)
        
        # If all strategies failed
        return {"final_data": {
            "container_number": state.get("tracking_number", "Unknown"),
            "status": "Error", 
            "reason": "All extraction strategies failed - results page could not be processed"
        }}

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
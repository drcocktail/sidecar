# tools.py
import logging
from typing import List, Dict
from playwright.sync_api import Page, ElementHandle

def get_page_content_summary(page: Page) -> str:
    """Gets a summary of the page content, including title and visible text."""
    try:
        title = page.title()
        text_content = page.evaluate("() => document.body.innerText")
        return f"Page Title: {title}\n\nVisible Text:\n{text_content[:5000]}"
    except Exception as e:
        logging.error(f"Could not get page content summary: {e}")
        return "Could not get page content summary."

def mark_interactive_elements(page: Page) -> List[Dict[str, str]]:
    """Marks all interactive elements on the page and returns their details."""
    js_script = """
    () => {
        const interactiveElements = Array.from(document.querySelectorAll('a, button, input, [role="button"], [onclick]'));
        const elementsData = [];
        interactiveElements.forEach((el, index) => {
            const agentId = `agent-id-${index}`;
            el.setAttribute('data-agent-id', agentId);
            elementsData.push({
                agent_id: agentId,
                tag: el.tagName.toLowerCase(),
                text: el.innerText || el.value || '',
                html: el.outerHTML,
            });
        });
        return elementsData;
    }
    """
    try:
        elements = page.evaluate(js_script)
        return elements
    except Exception as e:
        logging.error(f"Could not mark interactive elements: {e}")
        return []

def fill_input(page: Page, agent_id: str, text: str):
    """Fills a specific input field identified by its agent-id."""
    selector = f"[data-agent-id='{agent_id}']"
    element = page.query_selector(selector)
    if element:
        logging.info(f"Filling input {agent_id} with text: '{text}'")
        element.fill(text)
    else:
        raise ValueError(f"Could not find element with agent_id: {agent_id}")

def extract_page_data(page: Page, selectors: List[str]) -> Dict[str, str]:
    """Extracts data from the page based on a list of CSS selectors."""
    data = {}
    for selector in selectors:
        try:
            element = page.query_selector(selector)
            if element:
                data[selector] = element.inner_text()
        except Exception as e:
            logging.warning(f"Could not extract data for selector '{selector}': {e}")
            data[selector] = "Not found"
    return data 
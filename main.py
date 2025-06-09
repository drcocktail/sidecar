# main.py
import os
import logging
from playwright.sync_api import sync_playwright, Page, expect
from agent import create_agent
from dotenv import load_dotenv
import re
import json

load_dotenv()

# --- Constants ---
START_URLS = [
    "https://www.hmm21.com/company.do"
]
OBJECTIVE = "Find the tracking details for the HMM container 'HAMA58949900'."
MAX_ATTEMPTS = 1

LOG_LEVEL = logging.INFO
# ---

def main():
    """
    Main function to run the web automation agent.
    It will now try each URL in START_URLS until it finds a result.
    """
    logging.basicConfig(level=LOG_LEVEL, format='%(asctime)s - %(levelname)s - %(message)s')

    try:
        agent = create_agent()
    except ValueError as e:
        logging.critical(e)
        return

    with sync_playwright() as p:
        browser = p.firefox.launch(
            headless=False,
            firefox_user_prefs={"network.http.spdy.enabled.http2": False}
        )
        context = browser.new_context(
            ignore_https_errors=True,
            accept_language="en-US,en;q=0.9",
            
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:98.0) Gecko/20100101 Firefox/98.0",
            viewport={"width": 1920, "height": 1080},
            locale="en-US",
            timezone_id="America/New_York",
        )
        page = context.new_page()
        page.set_default_timeout(180000)

        final_result = None
        for i, start_url in enumerate(START_URLS):
            try:
                logging.info(f"▶️ Starting Attempt #{i+1} at URL: {start_url}")
                page.goto(start_url, wait_until="domcontentloaded", timeout=180000)
                
                # The agent's run method will now signal completion or failure
                result = agent.run(page, OBJECTIVE)
                
                # Check for a valid, non-error result
                if result and not result.get("error"):
                    logging.info(f"✅ Success! Final Result Found on {start_url}:")
                    logging.info(json.dumps(result, indent=2))
                    final_result = result
                    break # Exit the loop on success
                else:
                    logging.warning(f"❌ Attempt on {start_url} was a dud. Reason: {result.get('error', 'No details provided.')}")
                    if i < len(START_URLS) - 1:
                        logging.info(f"↪️ Backtracking to try next URL...")
                    
            except Exception as e:
                logging.error(f"❌ An unrecoverable error occurred on {start_url}: {e}", exc_info=True)
                page.screenshot(path=f"logs/error_screenshot_{i+1}.png")
                if i < len(START_URLS) - 1:
                    logging.info(f"↪️ Backtracking to try next URL...")
        
        if not final_result:
            logging.warning("💥 Agent failed to find the result on any of the provided paths.")

        context.close()

if __name__ == "__main__":
    main() 
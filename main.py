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
        import time, random
        # Use Chrome with aggressive anti-detection measures
        user_data_dir = f"/tmp/playwright_chrome_data_{int(time.time())}"
        
        context = p.chromium.launch_persistent_context(
            user_data_dir,
            headless=True,
            ignore_https_errors=True,
            ignore_default_args=["--enable-automation", "--enable-blink-features=AutomationControlled"],
            args=[
                "--disable-http2",
                "--disable-quic", 
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-web-security",
                "--disable-features=VizDisplayCompositor",
                "--disable-extensions",
                "--disable-plugins",
                "--disable-images", 
                "--disable-javascript-harmony-shipping",
                "--disable-ipc-flooding-protection",
                "--disable-background-networking",
                "--disable-background-timer-throttling",
                "--disable-renderer-backgrounding",
                "--disable-backgrounding-occluded-windows",
                "--disable-client-side-phishing-detection",
                "--disable-component-extensions-with-background-pages",
                "--disable-default-apps",
                "--disable-hang-monitor",
                "--disable-prompt-on-repost",
                "--disable-sync",
                "--metrics-recording-only",
                "--no-first-run",
                "--safebrowsing-disable-auto-update",
                "--password-store=basic",
                "--use-mock-keychain",
                "--disable-blink-features=AutomationControlled",
                "--disable-features=TranslateUI",
                "--disable-field-trial-config",
                "--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ],
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1366, "height": 768},
            locale="en-US",
            timezone_id="America/New_York",
            extra_http_headers={
                "Accept-Language": "en-US,en;q=0.9",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
                "Accept-Encoding": "gzip, deflate, br",
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
                "Sec-CH-UA": '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
                "Sec-CH-UA-Mobile": "?0",
                "Sec-CH-UA-Platform": '"macOS"',
                "Sec-Fetch-Dest": "document",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Site": "none",
                "Sec-Fetch-User": "?1",
                "Upgrade-Insecure-Requests": "1",
            },
        )
        page = context.new_page()
        page.set_default_timeout(180000)
        
        # Add stealth JavaScript to mask automation
        page.add_init_script("""
        // Remove webdriver property
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined,
        });
        
        // Mock plugins
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5],
        });
        
        // Mock languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en'],
        });
        
        // Mock chrome
        window.chrome = {
            runtime: {},
        };
        
        // Mock permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
        );
        """)

        final_result = None
        for i, start_url in enumerate(START_URLS):
            try:
                logging.info(f"▶️ Starting Attempt #{i+1} at URL: {start_url}")
                # Add initial random delay to avoid looking like a bot
                initial_delay = random.uniform(2, 5)
                logging.info(f"Waiting {initial_delay:.1f} seconds before navigation...")
                time.sleep(initial_delay)
                
                # Retry navigation with exponential backoff
                max_retries = 3
                for retry in range(max_retries):
                    try:
                        page.goto(start_url, wait_until="domcontentloaded", timeout=60000)
                        logging.info("✅ Navigation successful")
                        break
                    except Exception as nav_error:
                        if retry < max_retries - 1:
                            retry_delay = (2 ** retry) * random.uniform(1, 2)
                            logging.warning(f"Navigation failed (attempt {retry + 1}/{max_retries}): {nav_error}")
                            logging.info(f"Retrying in {retry_delay:.1f} seconds...")
                            time.sleep(retry_delay)
                        else:
                            raise nav_error
                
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
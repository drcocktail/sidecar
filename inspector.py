# inspector.py
from playwright.sync_api import sync_playwright
import time
import os

URL = "https://www.hmm21.com/company.do"
OUTPUT_FILE = "hmm_page.html"

def main():
    """
    Navigates to the specified URL using Playwright, waits for the page
    to load completely, and saves the full HTML content to a file.
    Includes a retry mechanism and a user agent to improve reliability.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # Emulate a common user agent
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        )
        page = context.new_page()
        
        for attempt in range(3):
            try:
                print(f"Navigating to {URL} (Attempt {attempt + 1}/3)...")
                # Use 'domcontentloaded' as it's more reliable than 'networkidle'
                page.goto(URL, wait_until="domcontentloaded", timeout=60000)
                
                # Wait for a specific element that indicates the main content is likely loaded
                page.wait_for_selector("body", timeout=30000)
                
                print("Page loaded. Getting HTML content...")
                html_content = page.content()
                
                with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                    f.write(html_content)
                    
                print(f"HTML content successfully saved to {os.path.abspath(OUTPUT_FILE)}")
                return # Exit after success

            except Exception as e:
                print(f"An error occurred on attempt {attempt + 1}: {e}")
                if attempt < 2:
                    print("Retrying in 5 seconds...")
                    time.sleep(5)
                else:
                    print("All attempts failed.")
        # The 'with' block ensures the browser is closed automatically.
        # No need for manual closing or checking if closed.

if __name__ == "__main__":
    main() 
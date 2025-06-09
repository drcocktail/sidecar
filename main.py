# main.py
import os
import logging
import sys
from playwright.sync_api import sync_playwright, Page
from agent import create_agent
from dotenv import load_dotenv
import json
import time
import random
import re

load_dotenv()

class WebAutomationChatbot:
    def __init__(self):
        self.playwright = None
        self.context = None
        self.page = None
        self.current_url = None
        try:
            self.agent = create_agent()
            # Optional: Log successful agent creation if logging is integrated here
            # logging.info("AI agent initialized successfully.")
        except Exception as e:
            print(f"❌ Critical error: Failed to initialize the AI agent: {e}")
            # logging.error(f"Failed to initialize AI agent: {e}", exc_info=True)
            self.agent = None
        
    def setup_browser(self):
        """Initialize browser with optimized settings for speed"""
        if self.playwright:
            return  # Already set up
            
        self.playwright = sync_playwright().__enter__()
        import tempfile
        temp_dir = tempfile.gettempdir()
        user_data_dir = os.path.join(temp_dir, f"playwright_chrome_data_{int(time.time())}")
        
        # Optimized browser settings for speed
        self.context = self.playwright.chromium.launch_persistent_context(
            user_data_dir,
            headless=False,  # Keep headless=False as requested
            ignore_https_errors=True,
            ignore_default_args=["--enable-automation", "--enable-blink-features=AutomationControlled"],
            args=[
                "--disable-http2",
                "--disable-dev-shm-usage", 
                "--no-sandbox",
                "--disable-web-security",
                "--disable-extensions",
                "--disable-plugins",
                "--disable-background-networking",
                "--disable-client-side-phishing-detection",
                "--disable-default-apps",
                "--disable-sync",
                "--no-first-run",
                "--disable-blink-features=AutomationControlled",
                "--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ],
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1366, "height": 768},
            locale="en-US",
            extra_http_headers={
                "Accept-Language": "en-US,en;q=0.9",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Cache-Control": "no-cache",
            },
        )
        self.page = self.context.new_page()
        self.page.set_default_timeout(60000)  # Increased for stability
        
        # Minimal stealth script for speed
        self.page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
        """)

    def extract_url_from_query(self, query):
        """Extract URL from natural language query"""
        # Look for URLs in the query
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, query)
        if urls:
            return urls[0]
        
        # Look for common domain patterns
        domain_patterns = [
            r'(?:on|from|at)\s+([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            r'([a-zA-Z0-9.-]+\.com)',
            r'([a-zA-Z0-9.-]+\.org)',
            r'([a-zA-Z0-9.-]+\.net)',
        ]
        
        for pattern in domain_patterns:
            matches = re.findall(pattern, query.lower())
            if matches:
                domain = matches[0]
                if not domain.startswith('http'):
                    return f"https://{domain}"
                return domain
        
        # Default to HMM if tracking container numbers are mentioned
        if re.search(r'\b[A-Z]{4}\d{7,8}\b', query):
            return "https://www.hmm21.com/company.do"
        
        return None

    def format_response(self, result):
        """Convert JSON result to natural language response"""
        if not result or result.get("error"):
            error_msg = result.get("error", "Unknown error occurred") if result else "No result returned"
            return f"❌ I encountered an issue: {error_msg}"
        
        # Check if it's tracking data
        if "container_number" in result:
            container = result.get("container_number", "Unknown")
            status = result.get("status", "Unknown")
            location = result.get("location", "Not specified")
            
            response = f"🚢 **Container Tracking Results**\n\n"
            response += f"📦 **Container:** {container}\n"
            response += f"📍 **Status:** {status}\n"
            
            if location and location != "Not specified":
                response += f"🌍 **Location:** {location}\n"
            
            events = result.get("events", [])
            if events:
                response += f"\n📋 **Tracking Events:**\n"
                for i, event in enumerate(events, 1):
                    date = event.get("date", "Unknown date")
                    desc = event.get("description", "No description")
                    response += f"   {i}. **{date}** - {desc}\n"
            
            return response
        
        # Generic response for other types of data
        response = "✅ **Information Found:**\n\n"
        for key, value in result.items():
            if key not in ["error"]:
                formatted_key = key.replace("_", " ").title()
                response += f"**{formatted_key:}** {value}\n"
        
        return response

    def chat_loop(self):
        """Main chatbot conversation loop"""
        print("🤖 Web Automation Assistant")
        print("=" * 60)
        print("I can help you extract information from websites!")
        print("Just tell me what you want to find and where to look.")
        print("Type 'quit' or 'exit' to stop.\\n")

        if not self.agent:
            print("❌ The AI agent could not be initialized. The chatbot cannot start.")
            return

        # Agent initialization moved to __init__
        # try:
        #     self.agent = create_agent()
        # except ValueError as e:
        #     print(f"❌ Failed to initialize agent: {e}")
        #     return

        while True:
            try:
                # Get user input
                query = input("💬 You: ").strip()
                
                if query.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print("👋 Goodbye! Thanks for using the Web Automation Assistant!")
                    break
                
                if not query:
                    print("🤔 Please tell me what you'd like me to find!")
                    continue

                print(f"\n🔍 Processing: {query}")
                
                # Extract URL from query
                url = self.extract_url_from_query(query)
                if not url:
                    print("❓ I couldn't find a website URL in your request.")
                    url = input("   Please provide the website URL: ").strip()
                    if not url:
                        continue

                # Setup browser if needed
                self.setup_browser()
                
                print(f"🌐 Navigating to: {url}")
                
                # Navigate with minimal delay
                start_time = time.time()
                try:
                    # Shorter initial delay for speed
                    delay = random.uniform(0.5, 1)
                    time.sleep(delay)
                    
                    self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    self.current_url = url
                    
                    # Run the agent
                    print("🧠 Analyzing page and executing automation...")
                    result = self.agent.run(self.page, query)
                    
                    end_time = time.time()
                    duration = end_time - start_time
                    
                    # Format and display response
                    response = self.format_response(result)
                    print(f"\n🤖 Assistant: {response}")
                    print(f"\n⏱️  Completed in {duration:.1f} seconds")
                    
                except Exception as e:
                    print(f"❌ Error during automation: {e}")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                
        # Cleanup
        self.cleanup()

    def cleanup(self):
        """Clean up browser resources"""
        try:
            if self.context:
                self.context.close()
            if self.playwright:
                self.playwright.__exit__(None, None, None)
        except:
            pass

def main():
    """Main entry point"""
    # Set up logging
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('automation.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Check for CLI mode (backward compatibility)
    if len(sys.argv) > 1:
        print("🔄 CLI mode detected - switching to chatbot mode for better experience!")
        time.sleep(2)
    
    # Start chatbot
    chatbot = WebAutomationChatbot()
    try:
        chatbot.chat_loop()
    except Exception as e:
        print(f"💥 Fatal error: {e}")
    finally:
        chatbot.cleanup()

if __name__ == "__main__":
    main()
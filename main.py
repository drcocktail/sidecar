# main.py
import os
import logging
import sys
import argparse
from playwright.sync_api import sync_playwright, Page
from agent import create_agent
from dotenv import load_dotenv
import json
import time
import random
import re
import tempfile

load_dotenv()

class WebAutomationChatbot:
    def __init__(self, verbose=False):
        # Set up logging based on verbose flag
        log_level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('automation.log'),
                logging.StreamHandler(sys.stdout) if verbose else logging.NullHandler()
            ]
        )
        
        self.playwright = None
        self.context = None
        self.page = None
        self.current_url = None
        self.verbose = verbose
        
        try:
            self.agent = create_agent()
            if verbose:
                logging.info("AI agent initialized successfully.")
        except Exception as e:
            print(f"❌ Critical error: Failed to initialize the AI agent: {e}")
            if verbose:
                logging.error(f"Failed to initialize AI agent: {e}", exc_info=True)
            self.agent = None
        
    def setup_browser(self):
        """Initialize browser with optimized settings for speed"""
        if self.playwright:
            return  # Already set up
            
        if self.verbose:
            print("🔧 Setting up browser...")
            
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
        self.page.set_default_timeout(30000)  # 30 second timeout
        
        # Minimal stealth script for speed
        self.page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
        """)
        
        if self.verbose:
            print("✅ Browser setup complete")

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
                response += f"**{formatted_key}:** {value}\n"
        
        return response

    def run_single_automation(self, url, objective):
        """Run a single automation task with given URL and objective"""
        if not self.agent:
            return {"error": "AI agent not initialized"}
        
        # Validate inputs
        if not url or not objective:
            return {"error": "Both URL and objective are required"}
        
        # Ensure URL has protocol
        if not url.startswith(('http://', 'https://')):
            url = f"https://{url}"
        
        try:
            self.setup_browser()
            
            if self.verbose:
                print(f"🌐 Navigating to: {url}")
                print(f"🎯 Objective: {objective}")
            
            # Navigate with timeout
            start_time = time.time()
            delay = random.uniform(0.5, 1)
            time.sleep(delay)
            
            self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
            self.current_url = url
            
            # Run the agent
            if self.verbose:
                print("🧠 Analyzing page and executing automation...")
            
            result = self.agent.run(self.page, objective)
            
            end_time = time.time()
            duration = end_time - start_time
            
            if self.verbose:
                print(f"⏱️  Completed in {duration:.1f} seconds")
            
            return result
            
        except Exception as e:
            error_msg = f"Automation failed: {str(e)}"
            if self.verbose:
                logging.error(error_msg, exc_info=True)
            return {"error": error_msg}
        finally:
            self.cleanup()

    def chat_loop(self):
        """Main chatbot conversation loop"""
        print("🤖 Web Automation Assistant")
        print("=" * 60)
        print("I can help you extract information from websites!")
        print("Just tell me what you want to find and where to look.")
        print("Type 'quit' or 'exit' to stop.\n")

        if not self.agent:
            print("❌ The AI agent could not be initialized. The chatbot cannot start.")
            return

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

                # Run single automation
                result = self.run_single_automation(url, query)
                
                # Format and display response
                response = self.format_response(result)
                print(f"\n🤖 Assistant: {response}")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except EOFError:
                print("\n\n👋 Input stream closed. Goodbye!")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                if self.verbose:
                    logging.error("Unexpected error in chat loop", exc_info=True)
                break
                
        # Cleanup
        self.cleanup()

    def cleanup(self):
        """Clean up browser resources"""
        try:
            if self.context:
                self.context.close()
            if self.playwright:
                self.playwright.__exit__(None, None, None)
        except Exception as e:
            if self.verbose:
                logging.warning(f"Cleanup warning: {e}")

def validate_api_key():
    """Validate that API key is configured"""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        print("❌ Error: Google API key not configured")
        print("   Please set your API key in the .env file")
        print("   Get your key from: https://aistudio.google.com/app/apikey")
        return False
    if len(api_key) < 20:
        print("❌ Error: API key appears to be invalid (too short)")
        return False
    return True

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="HMM Container Tracking Automation - AI-powered web automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                                          # Interactive mode
  python main.py -i                                       # Explicit interactive mode
  python main.py --url "https://hmm21.com" --objective "Track HAMA58949900"
  python main.py -v --url "seacargotracking.net" --objective "Find container status"
        """
    )
    
    parser.add_argument("--url", 
                        help="Target website URL (can be domain only)")
    parser.add_argument("--objective", 
                        help="What you want to accomplish (e.g., 'Track container HAMA58949900')")
    parser.add_argument("-i", "--interactive", 
                        action="store_true",
                        help="Run in interactive chatbot mode")
    parser.add_argument("-v", "--verbose", 
                        action="store_true",
                        help="Enable verbose logging and output")
    
    return parser.parse_args()

def main():
    """Main entry point"""
    args = parse_arguments()
    
    # Validate API key first
    if not validate_api_key():
        sys.exit(1)
    
    # Initialize chatbot
    chatbot = WebAutomationChatbot(verbose=args.verbose)
    
    try:
        # Determine mode of operation
        if args.interactive or (not args.url and not args.objective):
            # Interactive mode (default if no arguments provided)
            if args.verbose:
                print("🔄 Starting interactive mode")
            chatbot.chat_loop()
        else:
            # CLI mode with specific URL and objective
            if not args.url:
                print("❌ Error: --url is required when not in interactive mode")
                print("   Use -i for interactive mode, or provide both --url and --objective")
                sys.exit(1)
            if not args.objective:
                print("❌ Error: --objective is required when not in interactive mode")
                print("   Use -i for interactive mode, or provide both --url and --objective")
                sys.exit(1)
            
            if args.verbose:
                print("🔄 Starting CLI mode")
            
            # Run single automation
            result = chatbot.run_single_automation(args.url, args.objective)
            
            # Display result
            if result.get("error"):
                print(f"❌ {result['error']}")
                sys.exit(1)
            else:
                response = chatbot.format_response(result)
                print(response)
                
                # Also output raw JSON if verbose
                if args.verbose:
                    print(f"\n📋 Raw result: {json.dumps(result, indent=2)}")
                    
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"💥 Fatal error: {e}")
        if args.verbose:
            logging.error("Fatal error in main", exc_info=True)
        sys.exit(1)
    finally:
        chatbot.cleanup()

if __name__ == "__main__":
    main()
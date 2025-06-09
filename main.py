# main.py - CLI Chat Interface for Shipment Tracking Agent

import logging
import sys
import json
import importlib.util
from datetime import datetime
from playwright.sync_api import sync_playwright

# Load Enhanced Agent from agent.py file
def load_enhanced_agent():
    """Load the Enhanced Agent module from agent.py file"""
    spec = importlib.util.spec_from_file_location("enhanced_agent", "agent.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# --- Configuration ---
# Enhanced Agent handles site selection internally, starting with carrier-agnostic sites
LOG_LEVEL = logging.INFO
# ---

class ShipmentTrackingCLI:
    def __init__(self):
        self.setup_logging()
        self.browser = None
        self.page = None
        # Load and initialize Enhanced Agent
        agent_module = load_enhanced_agent()
        self.agent = agent_module.create_agent()
        self.session_history = []
        
    def setup_logging(self):
        """Configures logging for the application."""
        logging.basicConfig(
            level=LOG_LEVEL,
            format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
    def initialize_browser(self):
        """Initialize the browser and page."""
        if not self.browser:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=False)
            self.page = self.browser.new_page(ignore_https_errors=True)
            self.page.set_default_timeout(60000)
            print("🌐 Browser initialized successfully!")
            
    def close_browser(self):
        """Close the browser and cleanup."""
        if self.browser and self.browser.is_connected():
            self.browser.close()
            self.playwright.stop()
            self.browser = None
            self.page = None
            print("🔒 Browser closed.")
            
    def print_banner(self):
        """Print the CLI banner."""
        print("\n" + "="*60)
        print("🚢 SHIPMENT TRACKING AGENT - CLI INTERFACE")
        print("="*60)
        print("Welcome to the AI-powered shipment tracking system!")
        print("Now powered by Enhanced Agent with multi-site fallback and loop detection!")
        print("\nCommands:")
        print("  • Type your tracking request (e.g., 'Track HMM container HMMU2048983')")
        print("  • 'history' - View session history")
        print("  • 'clear' - Clear session history")
        print("  • 'exit' or 'quit' - Exit the application")
        print("  • 'help' - Show this help message")
        print("="*60 + "\n")
        
    def print_help(self):
        """Print help information."""
        print("\n📋 HELP - How to use the Shipment Tracking Agent:")
        print("\n🔍 Tracking Examples:")
        print("  • 'Track HMM container HMMU2048983'")
        print("  • 'Find tracking details for booking number ABC123'")
        print("  • 'Check status of Maersk shipment MEDU1234567'")
        print("  • 'Track Evergreen container EGHU9876543'")
        print("\n⚙️  Commands:")
        print("  • 'history' - View all tracking requests from this session")
        print("  • 'clear' - Clear the session history")
        print("  • 'status' - Check browser connection status")
        print("  • 'exit' or 'quit' - Close the application")
        print("\n💡 Tips:")
        print("  • Be specific about the carrier when known (HMM, Maersk, etc.)")
        print("  • Include the full tracking number or booking reference")
        print("  • The agent will automatically navigate to the appropriate website")
        print()
        
    def save_to_history(self, question: str, result: dict):
        """Save interaction to session history."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "result": result,
            "extracted_data": result.get('tracking_data', {}),
            "success": result.get('success', False)
        }
        self.session_history.append(entry)
        
    def print_history(self):
        """Print session history."""
        if not self.session_history:
            print("📝 No tracking requests in this session yet.")
            return
            
        print(f"\n📝 SESSION HISTORY ({len(self.session_history)} requests):")
        print("-" * 50)
        
        for i, entry in enumerate(self.session_history, 1):
            timestamp = datetime.fromisoformat(entry['timestamp']).strftime('%H:%M:%S')
            status = "✅ Success" if entry['success'] else "❌ No data found"
            
            print(f"{i}. [{timestamp}] {status}")
            print(f"   Q: {entry['question']}")
            
            if entry['extracted_data']:
                print("   📦 Extracted data:")
                for key, value in entry['extracted_data'].items():
                    if len(str(value)) < 100:  # Only show shorter values
                        print(f"      {key}: {value}")
            print()
            
    def format_tracking_result(self, result: dict) -> str:
        """Format the Enhanced Agent tracking result for display."""
        # Handle errors first
        if 'error' in result:
            return f"❌ Error occurred: {result['error']}"
            
        # Check if tracking was successful
        if not result.get('success', False):
            sites_attempted = result.get('sites_attempted', [])
            total_steps = result.get('total_steps', 0)
            
            output = "❌ No tracking data found.\n"
            output += f"🌐 Sites attempted: {len(sites_attempted)}\n"
            output += f"📊 Total steps executed: {total_steps}\n"
            
            if sites_attempted:
                output += "\n🔗 Sites tried:\n"
                for site in sites_attempted:
                    output += f"   • {site}\n"
                    
            return output
            
        # Success case - extract tracking data
        tracking_data = result.get('tracking_data', {})
        sites_attempted = result.get('sites_attempted', [])
        total_steps = result.get('total_steps', 0)
        
        if not tracking_data:
            return "✅ Task completed, but no specific tracking data was extracted."
            
        output = "✅ TRACKING DETAILS FOUND:\n"
        output += "=" * 40 + "\n"
        
        # Show basic completion info
        if tracking_data.get('status') == 'completed':
            output += f"📋 Status: Task completed successfully\n"
            output += f"🌐 Successful site: {tracking_data.get('site', 'Unknown')}\n"
        
        # Show execution stats
        output += f"📊 Total steps: {total_steps}\n"
        output += f"🔗 Sites attempted: {len(sites_attempted)}\n"
        
        # If there's additional tracking data, display it
        if isinstance(tracking_data, dict) and len(tracking_data) > 2:
            output += "\n📦 EXTRACTED DATA:\n"
            for key, value in tracking_data.items():
                if key not in ['status', 'site']:
                    output += f"   {key.replace('_', ' ').title()}: {value}\n"
        
        return output.strip()
        
    def process_tracking_request(self, question: str) -> dict:
        """Process a tracking request using Enhanced Agent."""
        print(f"🔍 Processing: {question}")
        print("🤖 Starting Enhanced Agent automation...")
        
        try:
            # Initialize browser if needed
            self.initialize_browser()
            
            # Run Enhanced Agent with the user's question as objective
            # Enhanced Agent handles multi-site navigation internally
            print("🚀 Enhanced Agent is working across multiple shipping sites...")
            result = self.agent.run(self.page, question)
            
            return result
            
        except Exception as e:
            logging.error(f"Error processing tracking request: {e}")
            return {
                'error': str(e),
                'success': False,
                'tracking_data': None,
                'objective': question
            }
            
    def run(self):
        """Main CLI loop."""
        self.print_banner()
        
        try:
            while True:
                try:
                    # Get user input
                    user_input = input("🚢 Ask me anything about shipment tracking: ").strip()
                    
                    if not user_input:
                        continue
                        
                    # Handle commands
                    if user_input.lower() in ['exit', 'quit']:
                        print("👋 Goodbye! Closing browser and exiting...")
                        break
                        
                    elif user_input.lower() == 'help':
                        self.print_help()
                        continue
                        
                    elif user_input.lower() == 'history':
                        self.print_history()
                        continue
                        
                    elif user_input.lower() == 'clear':
                        self.session_history.clear()
                        print("🗑️  Session history cleared.")
                        continue
                        
                    elif user_input.lower() == 'status':
                        browser_status = "Connected" if self.browser and self.browser.is_connected() else "Disconnected"
                        print(f"🔗 Browser status: {browser_status}")
                        continue
                        
                    # Process tracking request
                    print("\n" + "-" * 50)
                    result = self.process_tracking_request(user_input)
                    
                    # Display results
                    print("\n" + "=" * 50)
                    print("📋 RESULTS:")
                    print("=" * 50)
                    print(self.format_tracking_result(result))
                    
                    # Save to history
                    self.save_to_history(user_input, result)
                    
                    print("\n" + "=" * 50 + "\n")
                    
                except KeyboardInterrupt:
                    print("\n\n⚠️  Interrupted by user. Type 'exit' to quit properly.")
                    continue
                    
        except Exception as e:
            logging.error(f"Fatal error in CLI: {e}")
            print(f"💥 Fatal error: {e}")
            
        finally:
            self.close_browser()

def main():
    """Main function to start the CLI interface."""
    cli = ShipmentTrackingCLI()
    cli.run()

if __name__ == "__main__":
    main() 
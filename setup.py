#!/usr/bin/env python3
"""
HMM Container Tracking Automation - Setup Script
Cross-platform setup for Windows, macOS, and Linux
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors gracefully"""
    print(f"\n🔧 {description}...")
    try:
        if platform.system() == "Windows":
            # On Windows, use shell=True for better compatibility
            result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        else:
            # On Unix systems, split the command
            if isinstance(command, str):
                command = command.split()
            result = subprocess.run(command, check=True, capture_output=True, text=True)
        
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(f"   Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        print(f"   Error: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("   Please install Python 3.8 or higher")
        return False

def install_requirements():
    """Install Python requirements"""
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        return False
    
    # Upgrade pip first
    pip_upgrade = run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip")
    if not pip_upgrade:
        print("⚠️  Pip upgrade failed, continuing anyway...")
    
    # Install requirements
    return run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing Python dependencies")

def install_playwright_browsers():
    """Install Playwright browsers"""
    # First install playwright if not already installed
    playwright_install = run_command(f"{sys.executable} -m pip install playwright", "Installing Playwright")
    if not playwright_install:
        return False
    
    # Install browsers
    return run_command(f"{sys.executable} -m playwright install chromium", "Installing Chromium browser for Playwright")

def get_api_key():
    """Prompt user for Google API key"""
    print("\n🔑 Google API Key Setup")
    print("=" * 40)
    print("To use this application, you need a Google Gemini API key.")
    print("📍 Get your free key from: https://aistudio.google.com/app/apikey")
    print("\nSteps to get your API key:")
    print("1. Visit https://aistudio.google.com/app/apikey")
    print("2. Sign in with your Google account")
    print("3. Click 'Create API Key'")
    print("4. Copy the generated key")
    
    while True:
        print("\n" + "-" * 40)
        api_key = input("🔑 Please enter your Google API key (or 'skip' to set up later): ").strip()
        
        if api_key.lower() == 'skip':
            return None
        
        if not api_key:
            print("❌ API key cannot be empty. Please try again.")
            continue
        
        if len(api_key) < 20:
            print("❌ API key seems too short. Please check and try again.")
            continue
        
        # Basic validation - Google API keys typically start with certain patterns
        if not (api_key.startswith('AI') or len(api_key) > 30):
            print("⚠️  This doesn't look like a typical Google API key.")
            confirm = input("   Continue anyway? (y/N): ").strip().lower()
            if confirm not in ['y', 'yes']:
                continue
        
        return api_key

def create_env_file():
    """Create .env file with API key"""
    env_file = Path(".env")
    
    # Check if .env already exists and has a valid key
    if env_file.exists():
        try:
            with open(env_file, 'r') as f:
                content = f.read()
                if "GOOGLE_API_KEY=" in content and "your_gemini_api_key_here" not in content:
                    existing_key = content.split("GOOGLE_API_KEY=")[1].split('\n')[0].strip()
                    if len(existing_key) > 20:
                        print("✅ .env file with API key already exists")
                        return True
        except Exception:
            pass
    
    # Get API key from user
    api_key = get_api_key()
    
    try:
        with open(env_file, 'w') as f:
            f.write("# Google API Key for Gemini model\n")
            f.write("# Get your key from: https://aistudio.google.com/app/apikey\n")
            if api_key:
                f.write(f"GOOGLE_API_KEY={api_key}\n")
                print("✅ Created .env file with your API key")
            else:
                f.write("GOOGLE_API_KEY=your_gemini_api_key_here\n")
                print("✅ Created .env file template")
                print("   ⚠️  You chose to skip API key setup. Please edit .env before running the application")
        
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def check_api_key():
    """Check if API key is configured"""
    env_file = Path(".env")
    if not env_file.exists():
        return False
    
    try:
        with open(env_file, 'r') as f:
            content = f.read()
            if "your_gemini_api_key_here" in content:
                return False
            if "GOOGLE_API_KEY=" in content:
                key_part = content.split("GOOGLE_API_KEY=")[1].split('\n')[0].strip()
                if len(key_part) > 20:
                    return True
    except Exception:
        pass
    return False

def create_user_data_dir():
    """Create user_data directory for browser profile"""
    user_data_dir = Path("user_data")
    if not user_data_dir.exists():
        try:
            user_data_dir.mkdir()
            print("✅ Created user_data directory")
        except Exception as e:
            print(f"❌ Failed to create user_data directory: {e}")
            return False
    return True

def print_system_info():
    """Print system information"""
    print(f"🖥️  Operating System: {platform.system()} {platform.release()}")
    print(f"🐍 Python Version: {sys.version}")
    print(f"📁 Current Directory: {os.getcwd()}")

def print_final_instructions():
    """Print final setup instructions"""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60)
    
    if not check_api_key():
        print("\n⚠️  IMPORTANT: API key setup required")
        print("   You skipped the API key setup during installation.")
        print("   Before running the application:")
        print("   1. Edit the .env file")
        print("   2. Replace 'your_gemini_api_key_here' with your actual Google API key")
        print("   3. Get your key from: https://aistudio.google.com/app/apikey")
    else:
        print("\n✅ API key is configured and ready to use!")
    
    print(f"\n🧪 Test your installation:")
    if platform.system() == "Windows":
        print("   python test_installation.py")
    else:
        print("   python3 test_installation.py")
    
    print(f"\n🚀 To run the application:")
    if platform.system() == "Windows":
        print("   python main.py")
    else:
        print("   python3 main.py")
    
    print(f"\n💡 Example usage:")
    print('   python main.py --objective "Track container HAMA58949900"')
    print('   python main.py -i  # Interactive mode')
    print('   python main.py --url "seacargotracking.net" --objective "Track ABC123"')
    
    print(f"\n📖 For more usage examples, see README.md")

def main():
    """Main setup function"""
    print("🚢 HMM Container Tracking Automation - Setup")
    print("=" * 50)
    
    # Print system info
    print_system_info()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        print("❌ Failed to install Python dependencies")
        sys.exit(1)
    
    # Install Playwright browsers
    if not install_playwright_browsers():
        print("❌ Failed to install Playwright browsers")
        sys.exit(1)
    
    # Create .env file template
    create_env_file()
    
    # Create user_data directory
    create_user_data_dir()
    
    # Print final instructions
    print_final_instructions()

if __name__ == "__main__":
    main() 
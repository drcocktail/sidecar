#!/usr/bin/env python3
"""
Installation Test Script
Tests basic functionality to ensure everything is working correctly.
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test that all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import langgraph
        print("  ✅ langgraph")
    except ImportError as e:
        print(f"  ❌ langgraph: {e}")
        return False
    
    try:
        from google import genai
        print("  ✅ google-genai")
    except ImportError as e:
        print(f"  ❌ google-genai: {e}")
        return False
    
    try:
        import playwright
        print("  ✅ playwright")
    except ImportError as e:
        print(f"  ❌ playwright: {e}")
        return False
    
    try:
        from bs4 import BeautifulSoup
        print("  ✅ beautifulsoup4")
    except ImportError as e:
        print(f"  ❌ beautifulsoup4: {e}")
        return False
    
    try:
        import lxml
        print("  ✅ lxml")
    except ImportError as e:
        print(f"  ❌ lxml: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("  ✅ python-dotenv")
    except ImportError as e:
        print(f"  ❌ python-dotenv: {e}")
        return False
    
    return True

def test_local_modules():
    """Test that local modules can be imported"""
    print("\n🔍 Testing local modules...")
    
    try:
        import agent
        print("  ✅ agent.py")
    except ImportError as e:
        print(f"  ❌ agent.py: {e}")
        return False
    
    try:
        import main
        print("  ✅ main.py")
    except ImportError as e:
        print(f"  ❌ main.py: {e}")
        return False
    
    try:
        import prompts
        print("  ✅ prompts.py")
    except ImportError as e:
        print(f"  ❌ prompts.py: {e}")
        return False
    
    try:
        import tools
        print("  ✅ tools.py")
    except ImportError as e:
        print(f"  ❌ tools.py: {e}")
        return False
    
    return True

def test_env_file():
    """Test .env file configuration"""
    print("\n🔍 Testing .env file...")
    
    load_dotenv()
    
    if not os.path.exists(".env"):
        print("  ❌ .env file not found")
        return False
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("  ❌ GOOGLE_API_KEY not found in .env")
        return False
    
    if api_key == "your_gemini_api_key_here":
        print("  ⚠️  GOOGLE_API_KEY still has placeholder value")
        print("     Please update .env with your actual API key")
        return False
    
    if len(api_key) < 20:
        print("  ⚠️  GOOGLE_API_KEY appears too short (may be invalid)")
        return False
    
    print("  ✅ .env file configured")
    return True

def test_api_connection():
    """Test API connection (optional)"""
    print("\n🔍 Testing API connection...")
    
    try:
        from google import genai
        load_dotenv()
        
        client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
        models = client.models.list()
        
        if models:
            print("  ✅ API connection successful")
            return True
        else:
            print("  ❌ API connection failed (no models returned)")
            return False
            
    except Exception as e:
        error_msg = str(e).lower()
        if "api key" in error_msg or "unauthorized" in error_msg:
            print("  ❌ API key error - please check your key")
        elif "quota" in error_msg or "rate limit" in error_msg:
            print("  ⚠️  API quota/rate limit - but key seems valid")
            return True  # Key is probably valid, just quota issue
        else:
            print(f"  ❌ API connection error: {e}")
        return False

def test_playwright_browser():
    """Test Playwright browser installation"""
    print("\n🔍 Testing Playwright browser...")
    
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            # Try to launch browser
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto("data:text/html,<h1>Test</h1>")
            content = page.content()
            browser.close()
            
            if "Test" in content:
                print("  ✅ Playwright browser working")
                return True
            else:
                print("  ❌ Playwright browser test failed")
                return False
                
    except Exception as e:
        print(f"  ❌ Playwright browser error: {e}")
        print("     Try running: playwright install chromium")
        return False

def main():
    """Run all tests"""
    print("🧪 Installation Test Suite")
    print("=" * 40)
    
    tests = [
        ("Dependencies", test_imports),
        ("Local Modules", test_local_modules),
        ("Environment", test_env_file),
        ("API Connection", test_api_connection),
        ("Browser", test_playwright_browser),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"  💥 Test {test_name} crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 Test Results Summary")
    print("=" * 40)
    
    passed = 0
    total = len(tests)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:15} {status}")
        if result:
            passed += 1
    
    print("-" * 40)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your installation is ready.")
        print("   Run: python main.py -i")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the errors above.")
        if not results.get("Environment"):
            print("   💡 Most common issue: API key not configured in .env file")
        
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 
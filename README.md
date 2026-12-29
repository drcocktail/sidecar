[![Following a container at sea · Plate 11 of 30](https://raw.githubusercontent.com/drcocktail/drcocktail/main/plates/11.png)](https://github.com/drcocktail/drcocktail/blob/main/ATLAS.md)

# Sidecar · Container tracking

Track container bookings on shipping sites and save successful steps for the next lookup.

[Watch the demo](demo.mp4) or follow the agent’s decisions in [agent.py](agent.py).

## 📋 Submission Overview

This solution demonstrates:
- ✅ **Natural Language-Based Automation**: Zero hardcoded interactions, purely LLM-driven
- ✅ **Process Persistence**: Intelligent plan storage and reuse for efficiency
- ✅ **Full Adaptability**: Handles different booking IDs and website variations automatically

## 🛠️ Environment Setup

### Prerequisites
- Python 3.8 or higher
- Google API key for Gemini model
- Internet connection

### Quick Setup (Recommended)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/drcocktail/sidecar.git
   cd sidecar
   ```

2. **Run the automated setup script:**
   ```bash
   # On Windows:
   python setup.py
   
   # On macOS/Linux:
   python3 setup.py
   ```

   The setup script will:
   - ✅ Check Python version compatibility (3.8+)
   - ✅ Install all required dependencies
   - ✅ Install Playwright and Chromium browser
   - ✅ **Prompt you for your Google API key interactively**
   - ✅ Create `.env` file with your API key
   - ✅ Set up directory structure

   **🔑 API Key Setup:** The script will guide you through getting your free API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### Manual Installation (Alternative)

If you prefer manual setup:

1. **Create and activate virtual environment:**
   ```bash
   # Using venv
   python -m venv automation_env
   source automation_env/bin/activate  # On Windows: automation_env\Scripts\activate
   
   # OR using conda
   conda create -n automation_env python=3.9
   conda activate automation_env
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Create `.env` file:**
   ```bash
   # On Windows:
   echo GOOGLE_API_KEY=your_actual_key_here > .env
   
   # On macOS/Linux:
   echo "GOOGLE_API_KEY=your_actual_key_here" > .env
   ```

## 🚀 Usage

### Test Installation
```bash
python test_installation.py  # Validate everything is working
```

### Interactive Mode (Default)
```bash
python main.py              # Interactive chatbot mode
python main.py -i            # Explicit interactive mode
python main.py -v            # Verbose logging
```

### CLI Mode
```bash
# Direct automation with URL and objective
python main.py --url "https://seacargotracking.net" --objective "Track container HAMA58949900"

# Domain-only URL (https:// added automatically)
python main.py --url "hmm21.com" --objective "Track HAMA58949900"

# Verbose output with raw JSON results
python main.py -v --url "seacargotracking.net" --objective "Find container status for ABC123"
```

### Example Objectives
```bash
# Container tracking
python main.py --url "hmm21.com" --objective "Track container HAMA58949900"

# General information extraction  
python main.py --url "example.com" --objective "Find pricing information for premium plans"

# Multi-step automation
python main.py --url "booking-site.com" --objective "Check availability for booking ID 12345"
```

## 📊 Output Verification

### Expected Output Format
The system returns structured JSON data that can be easily verified:

```json
{
  "container_number": "HAMA58949900",
  "status": "Vessel Departure from POL", 
  "location": "HAMBURG, GERMANY",
  "events": [
    {
      "date": "2025-04-27 14:14",
      "description": "Vessel Departure from POL (HMM OAKLAND 0133E)"
    },
    {
      "date": "2025-04-26 11:08", 
      "description": "Vessel Loading at POL (HMM OAKLAND 0133E)"
    }
  ]
}
```

### Verification Methods

1. **Data Validation**: Each extracted field is validated for format and completeness
2. **Cross-Reference**: Results can be manually verified against the original website
3. **Error Detection**: System clearly identifies and reports extraction failures
4. **Timestamp Verification**: Event dates are parsed and validated for logical sequence

### Error Handling
```json
{
  "container_number": "INVALID123",
  "status": "Error",
  "reason": "Invalid tracking number format or container not found"
}
```

## 🔄 Adaptability and Generalization Approach

### Plan Storage and Reuse System

Our solution achieves adaptability through several key mechanisms:

#### 1. **Domain-Based Plan Storage**
- Each website gets its own automation plan stored in `plans.json`
- Plans are automatically generated the first time a website is accessed
- Subsequent visits reuse the stored plan for efficiency

#### 2. **Dynamic Tracking Number Substitution**
```json
{
  "tool": "type",
  "args": {
    "selector": "#tracking-input",
    "text": "{tracking_number}"  // Automatically replaced with actual ID
  }
}
```

#### 3. **Pattern-Based ID Recognition**
The system recognizes various booking ID formats:
- **HMM Format**: `HAMA58949900` (4 letters + 8 digits)
- **Generic**: `ABC123456789` (3 letters + 8+ digits)
- **Flexible**: Any alphanumeric combination 10-15 characters

#### 4. **Website Structure Adaptation**
- **HTML Analysis**: LLM analyzes full page HTML to understand structure
- **Selector Generation**: Creates robust CSS selectors dynamically
- **Fallback Strategies**: Multiple extraction approaches handle layout changes

#### 5. **Continuous Learning**
- Successful automation plans are automatically saved
- Failed attempts trigger plan regeneration
- System improves accuracy over time

### Handling Website Variations

The system handles different scenarios:

1. **New Booking IDs**: Automatically extracts and substitutes into existing plans
2. **Website Updates**: Re-analyzes HTML and generates new plans when needed  
3. **Different Domains**: Creates domain-specific plans (e.g., HMM vs. Maersk vs. Seacargotracking)
4. **Layout Changes**: Falls back to LLM-based analysis when stored selectors fail

## 🏗️ Architecture Overview

### Core Components

- **`main.py`**: CLI interface and browser orchestration
- **`agent.py`**: LLM-powered automation agent with plan management
- **`prompts.py`**: Natural language prompts for HTML analysis and plan generation
- **`plans.json`**: Persistent storage for automation plans
- **`tools.py`**: Browser interaction utilities

### Workflow

1. **URL Detection**: Extract target website from user objective
2. **Plan Check**: Look for existing automation plan for the domain
3. **Plan Execution**: Use stored plan OR generate new plan via LLM
4. **Data Extraction**: Execute plan and extract structured results
5. **Plan Storage**: Save successful plans for future reuse

## 🎥 Demo Video

[Demo Video Link] - *Video demonstration showing the system tracking different HMM booking IDs and adapting to website variations*

## 🔍 Key Features

### Anti-Detection Capabilities
- Chrome-based stealth browsing
- Human-like timing and interactions  
- Realistic headers and user agents
- Automatic CAPTCHA and bot protection bypass

### Robustness
- Multiple extraction strategies
- Graceful error handling
- Retry mechanisms for failed operations
- Detailed logging for debugging

### Performance
- Plan reuse eliminates redundant LLM calls
- Optimized browser settings for speed
- Concurrent operation support

## 📝 Development Notes

### Cross-Platform Compatibility

The system is fully compatible with:
- ✅ **Windows 10/11** (Python 3.8+)
- ✅ **macOS** (Intel and Apple Silicon)
- ✅ **Linux** (Ubuntu, CentOS, etc.)

**Windows-Specific Notes:**
- Uses `tempfile.gettempdir()` for cross-platform temporary directory handling
- All file paths use `os.path.join()` for Windows compatibility
- Browser data stored in `%TEMP%` directory on Windows
- Setup script handles Windows command execution properly

### Browser Configuration
The system uses Chromium with specific configurations to bypass detection:
- Disabled automation flags
- Custom user agents
- HTTP/2 and QUIC disabled for stability
- Stealth JavaScript injection

### LLM Integration
- Uses Google Gemini 2.5 Flash for plan generation
- JSON-structured prompts for consistent output
- Error handling for API failures and rate limits

## 🔧 Troubleshooting

### Common Issues

1. **Browser Not Found**: Run `playwright install chromium`
2. **API Key Error**: Check `.env` file and API key validity
3. **Timeout Issues**: Some websites may require longer wait times
4. **Plan Generation Fails**: Check internet connection and API quota

### Support
For issues or questions, check the logs in the console output for detailed error messages.

---

**Built for the HMM Container Tracking Automation Challenge - Demonstrating Natural Language Web Automation with AI**

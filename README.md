# 🚀 Generic Web Automation Agent

A powerful, LLM-driven web automation system that can learn and reuse plans for different websites.

## ✨ Features

- **🧠 Smart Plan Storage**: Automatically learns and stores website-specific automation plans
- **💬 CLI Interface**: Interactive and command-line driven operation  
- **🔄 Plan Reuse**: Reuses successful plans for faster execution
- **🛡️ Anti-Detection**: Advanced stealth techniques to bypass bot protection
- **📊 Multiple Extraction Strategies**: Robust data extraction with fallback approaches
- **🌐 Generic Architecture**: Works with any website, not just shipping trackers

## 🛠️ Installation

```bash
pip install -r requirements.txt
```

## 📖 Usage

### Command Line Interface

```bash
# Use default HMM tracking
python main.py

# Specify URL and objective
python main.py --url "https://example.com" --objective "Find tracking info for ABC123"

# Interactive mode
python main.py -i

# Verbose logging
python main.py -v
```

### Interactive Mode

```bash
python main.py -i
```

The system will prompt you for:
- Target website URL
- Your objective (what you want to accomplish)

## 📁 Plan Storage System

The agent automatically stores successful automation plans in `plans.json`:

```json
{
  "hmm21.com": {
    "name": "HMM Container Tracking",
    "description": "Plan for tracking containers on HMM website", 
    "plan": [
      {
        "tool": "click",
        "args": {"selector": "div.background_navy li:has-text('Track & Trace')"}
      },
      {
        "tool": "type", 
        "args": {"selector": "#selectTnt", "text": "{tracking_number}"}
      },
      {
        "tool": "click",
        "args": {"selector": "button[onclick*='gotoTrkNTrc']"}
      },
      {"tool": "extract"}
    ],
    "tracking_number_patterns": [
      "\\b[A-Z]{4}\\d{8}\\b",
      "\\b[A-Z]{3}\\d{8}\\b"
    ]
  }
}
```

### Plan Execution Flow

1. **Check Stored Plan**: Agent first checks if a plan exists for the target domain
2. **Use Stored Plan**: If found, uses the stored plan with tracking number substitution  
3. **Generate New Plan**: If no plan exists, generates one using LLM and HTML analysis
4. **Auto-Save**: Successful plans are automatically saved for future use

## 🏗️ Architecture

### Core Components

- **`main.py`**: CLI interface and browser orchestration
- **`agent.py`**: Core automation agent with plan management
- **`prompts.py`**: Generic, reusable prompts for LLM planning
- **`plans.json`**: Website-specific plan storage
- **`tools.py`**: Browser automation utilities

### Agent Workflow

```mermaid
graph TD
    A[Load Page] --> B{Plan Exists?}
    B -->|Yes| C[Use Stored Plan]
    B -->|No| D[Generate New Plan]
    D --> E[Execute Plan]
    C --> E
    E --> F[Extract Results]
    E --> G{Plan Successful?}
    G -->|Yes| H[Save Plan]
    G -->|No| F
    H --> F
```

## 🔧 Anti-Detection Features

- **Chrome-based**: Uses Chromium for better compatibility
- **Stealth JavaScript**: Removes automation signatures
- **Protocol Optimization**: Disables HTTP/2, QUIC for stability  
- **Random Delays**: Human-like timing patterns
- **Header Spoofing**: Realistic browser headers

## 📊 Extraction Strategies

The agent uses multiple fallback strategies:

1. **Direct Extraction**: Standard page content parsing
2. **Screenshot + Raw HTML**: For problematic pages
3. **Force Reload**: Last resort with different load strategy

## 🎯 Examples

### Container Tracking
```bash
python main.py --url "https://www.hmm21.com/company.do" --objective "Track container HAMA58949900"
```

### General Web Automation
```bash
python main.py --url "https://example.com" --objective "Find pricing information for product XYZ"
```

## 🚀 Key Improvements

### From HMM-Specific to Generic

- ✅ **Removed hardcoded HMM selectors** from prompts
- ✅ **Added domain-based plan storage** and retrieval
- ✅ **Generic HTML analysis** prompts
- ✅ **Flexible tracking number patterns** per domain
- ✅ **CLI interface** for easy interaction

### Performance & Reliability

- ✅ **Plan reuse** eliminates repeated LLM calls
- ✅ **Chrome-based engine** for better SSL handling
- ✅ **Multiple extraction strategies** for robustness
- ✅ **Automatic plan saving** for continuous learning

## 🔮 Future Enhancements

- [ ] Plan validation and testing
- [ ] Multi-step objective handling
- [ ] Visual element detection
- [ ] Plan sharing between users
- [ ] Web interface for plan management

---

**Built with ❤️ for bypassing heavy bot protection and making web automation accessible!**

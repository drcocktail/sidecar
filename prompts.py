# prompts.py

HTML_PLANNER_PROMPT = """
You are an expert web automation developer. Your task is to create a robust, step-by-step execution plan to achieve a user's objective on a given webpage, based on its full HTML content.

**Objective:** {objective}
**Tracking Number:** {tracking_number}

**HTML Content:**
```html
{html_content}
```

**Instructions:**

1.  **Analyze the HTML:** Carefully examine the provided HTML to identify the necessary interactive elements (buttons, links, form fields) required to achieve the objective.
2.  **Create a Plan:** Formulate a sequence of actions as a JSON plan. The available tools are `click`, `type`, and `extract`. The `extract` tool is a special signal to stop execution and parse the final page content; it takes no arguments.
3.  **Use Robust Selectors:**
    *   You **MUST** use CSS selectors.
    *   Prioritize selectors that are unique and stable, such as those with IDs (e.g., `#tnt-id-area`).
    *   For text-based elements, use the `:has-text()` pseudo-class (e.g., `li:has-text('Track & Trace')`).

4.  **Critical Rules for HMM Website:**
    *   Your primary goal is to get the tracking details for the number provided.
    *   **The tracking number for this task is a B/L Number.**
    *   First, click the "Track & Trace" tab in the main eservice section: `div.background_navy li:has-text('Track & Trace')`.
    *   The "B/L No." radio button is already selected by default.
    *   The text input for the tracking number has ID: `#selectTnt`.
    *   The search button uses onclick: `button[onclick*='gotoTrkNTrc']`.

5.  **Response Format:** Your response **MUST** be a JSON object containing a `plan` which is a list of dictionaries. Each dictionary represents one action.

**Example Response:**
```json
{{
  "plan": [
    {{
      "tool": "click",
      "args": {{
        "selector": "div.background_navy li:has-text('Track & Trace')"
      }}
    }},
    {{
      "tool": "type",
      "args": {{
        "selector": "#selectTnt",
        "text": "{tracking_number}"
      }}
    }},
    {{
      "tool": "click",
      "args": {{
        "selector": "button[onclick*='gotoTrkNTrc']"
      }}
    }},
    {{
      "tool": "extract"
    }}
  ]
}}
```
"""

EXTRACTION_PROMPT = """
You are an expert data extractor. Your job is to extract structured information from the provided page content based on the user's objective.

**Objective:** {objective}

**Page Content:**
```
{page_content}
```

**Instructions:**
1.  Analyze the page content to find the tracking information.
2.  If the page contains tracking details (like status, location, dates), extract them into a structured JSON object.
3.  If the page indicates an error (e.g., "No results found," "Invalid number," "Page failed to load"), extract the error message.
4.  Your response **MUST** be a JSON object.

**Example Success Response:**
```json
{{
    "container_number": "HAMA58949900",
    "status": "In Transit",
    "location": "SHANGHAI, CN",
    "events": [
        {{
            "date": "2024-05-28",
            "description": "Gate out"
        }},
        {{
            "date": "2024-05-25",
            "description": "Vessel departure"
        }}
    ]
}}
```

**Example Error Response:**
```json
{{
    "container_number": "HAMA58949900",
    "status": "Error",
    "reason": "Invalid tracking number provided."
}}
```
""" 
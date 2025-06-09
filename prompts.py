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
    *   The page has a main tab for "Track & Trace". You MUST click this first to reveal the main tracking form.
    *   **The tracking number for this task is a B/L Number.**
    *   After revealing the main form, you will see several sub-tabs. You **MUST** then click the element that contains the visible text "B/L No." to select it. Use a text-based selector for this.
    *   The text input for the tracking number has the ID `selectTnt`.
    *   For the search button, use the `onclick` attribute `gotoTrkNTrc()`. This is more stable than the button's text.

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
      "tool": "click",
      "args": {{
        "selector": "label:has-text('B/L No.')"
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
You are an expert data extraction agent. Your task is to extract specific information from the provided page content based on the user's objective.

**Objective:** {objective}

**Page Content:**
```
{page_content}
```

**Instructions:**

1.  Analyze the page content to find the requested information.
2.  If the information is present, extract it into a structured JSON object.
3.  If the information is not present or an error is indicated (e.g., "No data found", "Invalid tracking number"), your JSON response should reflect that. Note any error messages you see.
4.  If the page seems to have failed to load or is showing a network error, report that.

**Example Success Response:**
```json
{{
    "container_number": "HAMA58949900",
    "status": "Delivered",
    "location": "New York, NY",
    "details": {{
        "origin": "Shanghai, CN",
        "destination": "New York, NY",
        "events": [
            {{"timestamp": "2024-05-01T10:00:00Z", "status": "Vessel Departure"}},
            {{"timestamp": "2024-05-15T14:30:00Z", "status": "Vessel Arrival"}}
        ]
    }}
}}
```

**Example Error Response:**
```json
{{
    "container_number": "HAMA58949900",
    "status": "Not Found",
    "reason": "The tracking number could not be found on the carrier's website."
}}
```

**Your response MUST be a single JSON object.**
""" 
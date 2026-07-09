import json
import re
from typing import Dict, Any, Optional

def extract_json_from_text(text: str) -> Dict[str, Any]:
    """
    Tolerant JSON extractor that handles raw JSON, markdown-wrapped JSON,
    and partial text prefixes.
    """
    text = text.strip()
    
    # 1. Try direct loading
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
        
    # 2. Try extracting from ```json ... ``` code blocks
    json_block = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    if json_block:
        try:
            return json.loads(json_block.group(1).strip())
        except json.JSONDecodeError:
            pass

    # 3. Try extracting from any ``` ... ``` blocks
    any_block = re.search(r"```\s*(.*?)\s*```", text, re.DOTALL)
    if any_block:
        try:
            return json.loads(any_block.group(1).strip())
        except json.JSONDecodeError:
            pass
            
    # 4. Try scanning for the first '{' and matching last '}'
    first_brace = text.find('{')
    last_brace = text.rfind('}')
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        candidate = text[first_brace:last_brace+1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass
            
    # 5. Return empty dictionary on complete failure
    return {}

def format_error_message(error: Exception) -> str:
    return f"An error occurred: {str(error)}"

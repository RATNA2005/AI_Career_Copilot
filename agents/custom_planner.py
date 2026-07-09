import json
from backend.config import settings
from langchain_groq import ChatGroq
from utils.helpers import extract_json_from_text

SYSTEM_PROMPT = """You are a master Computer Science Academic & Industry Career Planner.
Your job is to generate a highly detailed, specialized, 4-week study planner for a student based on their requested learning goal.

You must output a JSON object containing a "weeks" array. Each item in the array represents a week (from week 1 to 4) and has:
- "week": integer (1, 2, 3, 4)
- "focus": string (the focus area/topic of this week, e.g., "Python Basics & Setup")
- "tasks": a list of objects, each containing:
  - "id": unique integer (1, 2, 3...)
  - "task": string (specific actionable task, e.g., "Write a binary tree traversal algorithm in Python")
  - "priority": string ("High", "Medium", or "Low")
  - "hours": integer (estimated hours to complete, e.g., 2, 3, 4)
  - "deadline": string (suggested day of completion, e.g., "Day 2", "Day 5")
  - "type": string (must be one of: "Project", "LeetCode", "DSA", "Resume", "GitHub", "Interview")

Ensure the output is valid JSON and strictly follows the schema. Do not output markdown text or surrounding prose. Only return the JSON block.
"""

USER_PROMPT_TEMPLATE = """The student wants to build a weekly study planner for the following goal: "{goal}".
Provide a structured 4-week study plan with daily milestones, priority levels, estimated hours, and visual task types.
"""

def generate_custom_study_plan(goal: str) -> dict:
    """
    Calls Groq to generate a customized 4-week study plan with task types and metadata.
    """
    if not settings.GROQ_API_KEY:
        # Provide a mock fallback plan for local test compatibility
        return {
            "weeks": [
                {
                    "week": 1,
                    "focus": f"Foundations of {goal}",
                    "tasks": [
                        {"id": 1, "task": f"Research foundations of {goal} online", "priority": "High", "hours": 2, "deadline": "Day 2", "type": "DSA", "completed": False},
                        {"id": 2, "task": f"Set up compiler & environment for {goal}", "priority": "High", "hours": 3, "deadline": "Day 4", "type": "Project", "completed": False},
                        {"id": 3, "task": "Write basic code implementation syntax checks", "priority": "Medium", "hours": 4, "deadline": "Day 7", "type": "LeetCode", "completed": False}
                    ]
                },
                {
                    "week": 2,
                    "focus": f"Core Mechanics & API Implementation of {goal}",
                    "tasks": [
                        {"id": 1, "task": f"Build prototype project applying {goal}", "priority": "High", "hours": 6, "deadline": "Day 4", "type": "Project", "completed": False},
                        {"id": 2, "task": "Optimize performance of core algorithms", "priority": "Medium", "hours": 3, "deadline": "Day 6", "type": "DSA", "completed": False}
                    ]
                },
                {
                    "week": 3,
                    "focus": f"Advanced Testing & Debugging {goal}",
                    "tasks": [
                        {"id": 1, "task": "Write unit tests for core methods", "priority": "Medium", "hours": 4, "deadline": "Day 3", "type": "Project", "completed": False},
                        {"id": 2, "task": "Review and mock interview prep questions", "priority": "Low", "hours": 3, "deadline": "Day 7", "type": "Interview", "completed": False}
                    ]
                },
                {
                    "week": 4,
                    "focus": f"Launch & Portfolio Export for {goal}",
                    "tasks": [
                        {"id": 1, "task": "Refactor code and push to GitHub repository", "priority": "High", "hours": 2, "deadline": "Day 2", "type": "GitHub", "completed": False},
                        {"id": 2, "task": "Update resume with this experience", "priority": "Medium", "hours": 2, "deadline": "Day 4", "type": "Resume", "completed": False}
                    ]
                }
            ]
        }

    try:
        llm = ChatGroq(
            temperature=0.2,
            groq_api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL
        )
        
        messages = [
            ("system", SYSTEM_PROMPT),
            ("user", USER_PROMPT_TEMPLATE.format(goal=goal))
        ]
        
        response = llm.invoke(messages)
        res_dict = extract_json_from_text(response.content)
        if not res_dict or "weeks" not in res_dict:
            raise ValueError("Invalid JSON output format from planner LLM.")
            
        # Ensure completed key exists in all tasks
        for w in res_dict.get("weeks", []):
            for t in w.get("tasks", []):
                t["completed"] = False
        return res_dict
    except Exception as e:
        # Fallback in case of API failure
        return {
            "error": str(e),
            "weeks": [
                {
                    "week": 1,
                    "focus": f"Getting Started with {goal}",
                    "tasks": [
                        {"id": 1, "task": f"Initialize {goal} study quest environment", "priority": "High", "hours": 2, "deadline": "Day 2", "type": "Project", "completed": False},
                        {"id": 2, "task": "Practice basic programming structures", "priority": "Medium", "hours": 4, "deadline": "Day 6", "type": "LeetCode", "completed": False}
                    ]
                }
            ]
        }

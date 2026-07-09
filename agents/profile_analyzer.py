import json
from langchain_groq import ChatGroq
from backend.config import settings
from prompts.analyzer_prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from utils.helpers import extract_json_from_text

def analyze_profile(year: str, specialization: str, resume_text: str = "", scraped_data: dict = None) -> dict:
    """
    Invokes the Profile Analyzer Agent using Groq Llama 3 to analyze student profiles.
    Falls back to mock data if GROQ_API_KEY is not set.
    """
    if not settings.GROQ_API_KEY:
        # Fallback Mock data
        return {
            "summary": f"Onboarding profile analysis for a {year} student specializing in {specialization}. (Note: GROQ_API_KEY is missing, showing demo analysis).",
            "strengths": [
                "Computer Science Fundamentals", 
                "Object Oriented Programming", 
                "Problem Solving"
            ],
            "gaps": [
                f"Specialization-specific project in {specialization}",
                "Web application deployment",
                "Advanced industry frameworks"
            ],
            "github_feedback": "Ensure pinned repositories contain clear README files and structured commits.",
            "hackerrank_feedback": "Aim for a 3-star or higher badge in Python/Problem Solving to showcase algorithms proficiency."
        }
        
    try:
        llm = ChatGroq(
            temperature=0.1,
            groq_api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL
        )
        
        scraped_str = json.dumps(scraped_data or {}, indent=2)
        user_message = USER_PROMPT_TEMPLATE.format(
            year=year,
            specialization=specialization,
            resume_text=resume_text or "No resume uploaded.",
            scraped_data=scraped_str
        )
        
        messages = [
            ("system", SYSTEM_PROMPT),
            ("user", user_message)
        ]
        
        response = llm.invoke(messages)
        analysis_dict = extract_json_from_text(response.content)
        
        # Ensure structural consistency
        if not analysis_dict:
            raise ValueError("Failed to extract JSON from agent response.")
            
        return analysis_dict
    except Exception as e:
        # Fallback in case of call/parsing failure
        return {
            "summary": "Profile analysis compilation error.",
            "strengths": ["Technical foundations"],
            "gaps": ["Error parsing AI recommendations, check logs"],
            "github_feedback": f"Error: {str(e)}",
            "hackerrank_feedback": "N/A"
        }

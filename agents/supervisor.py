from backend.workflow import career_roadmap_workflow
from typing import Dict, Any

def execute_supervisor_roadmap(
    user_id: int, 
    year: str, 
    specialization: str, 
    resume_text: str = "", 
    scraped_data: dict = None
) -> Dict[str, Any]:
    """
    Supervisor entrypoint. 
    Runs the compiled LangGraph workflow to coordinate Profile analysis -> Research -> Career planning.
    """
    initial_state = {
        "user_id": user_id,
        "year": year,
        "specialization": specialization,
        "resume_text": resume_text,
        "scraped_data": scraped_data or {},
        "profile_analysis": None,
        "research_findings": None,
        "research_sources": None,
        "research_domains": None,
        "roadmap_results": None
    }
    
    try:
        # Run the workflow synchronously
        final_state = career_roadmap_workflow.invoke(initial_state)
        return final_state
    except Exception as e:
        print(f"Error running supervisor workflow: {str(e)}")
        # Return graceful failure state matching output keys
        return {
            "user_id": user_id,
            "year": year,
            "specialization": specialization,
            "resume_text": resume_text,
            "scraped_data": scraped_data or {},
            "profile_analysis": {
                "summary": "Profile analyzer failed to complete workflow execution.",
                "strengths": [],
                "gaps": ["Workflow failure context"]
            },
            "research_findings": "Research failed to complete.",
            "research_sources": [],
            "research_domains": [],
            "roadmap_results": {
                "roadmap": {"short_term": [], "medium_term": [], "long_term": []},
                "study_plan": []
            }
        }

from langchain_groq import ChatGroq
from backend.config import settings
from services.faiss_embeddings import search_user_index
from prompts.roadmap_prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from utils.helpers import extract_json_from_text
import json

def generate_roadmap_and_plan(user_id: int, specialization: str, profile_analysis: dict, research_findings: str) -> dict:
    """
    Generates a career roadmap and weekly study planner. 
    Retrieves syllabus/guide context from FAISS (RAG) if uploaded.
    """
    # 1. Retrieve RAG context from FAISS
    query = f"{specialization} curriculum roadmap skills core syllabus"
    docs = search_user_index(user_id, query, k=3)
    rag_context = ""
    if docs:
        rag_context = "\n---\n".join([f"Source: {doc.metadata.get('source', 'Uploaded doc')}\nContent: {doc.page_content}" for doc in docs])
    else:
        rag_context = "No additional reference documents or syllabus uploads found in FAISS store."
        
    if not settings.GROQ_API_KEY:
        # Fallback Mock data matching JSON schema
        return {
            "roadmap": {
                "short_term": [
                    f"Consolidate core principles of {specialization}.",
                    "Build a foundational portfolio project using Git.",
                    "Review data structures & algorithms for interview prep."
                ],
                "medium_term": [
                    "Apply for summer internships in software roles.",
                    f"Contribute to open source projects related to {specialization}.",
                    "Practice coding assessments regularly on HackerRank."
                ],
                "long_term": [
                    f"Secure a full-time entry-level role in {specialization}.",
                    "Design and implement scalable system-level architectures.",
                    "Build professional brand visibility on LinkedIn."
                ]
            },
            "study_plan": [
                {
                    "week": 1,
                    "topics": "Foundational Coding & Version Control",
                    "tasks": [
                        "Complete basic syntax review and object-oriented exercises.",
                        "Set up a local workspace and host code on GitHub.",
                        "Solve 5 practice problems on HackerRank."
                    ]
                },
                {
                    "week": 2,
                    "topics": f"Core {specialization} Project Setup",
                    "tasks": [
                        "Create application blueprints and list project dependencies.",
                        "Set up a clean model/view directory layout.",
                        "Connect to local storage or dummy database."
                    ]
                },
                {
                    "week": 3,
                    "topics": "APIs, Routing & Storage Integrations",
                    "tasks": [
                        "Expose REST endpoints for your project data.",
                        "Implement basic query operations and schema validation.",
                        "Write unit tests to verify CRUD behavior."
                    ]
                },
                {
                    "week": 4,
                    "topics": "Testing, Documentation & Packaging",
                    "tasks": [
                        "Write a comprehensive README.md with setup instructions.",
                        "Configure basic logs and environment variables.",
                        "Draft and export your final portfolio project deck."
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
        
        profile_str = json.dumps(profile_analysis, indent=2)
        user_message = USER_PROMPT_TEMPLATE.format(
            profile_analysis=profile_str,
            research_findings=research_findings,
            rag_context=rag_context
        )
        
        messages = [
            ("system", SYSTEM_PROMPT),
            ("user", user_message)
        ]
        
        response = llm.invoke(messages)
        roadmap_dict = extract_json_from_text(response.content)
        
        # Validate schema shape, if missing key parts, create dummy structure
        if not roadmap_dict or "roadmap" not in roadmap_dict or "study_plan" not in roadmap_dict:
            raise ValueError("Roadmap or study plan missing from JSON output.")
            
        return roadmap_dict
    except Exception as e:
        return {
            "error": f"Failed to generate roadmap: {str(e)}",
            "roadmap": {
                "short_term": ["Prepare for interview questions"],
                "medium_term": ["Build personal portfolio web apps"],
                "long_term": ["Gain full-time role"]
            },
            "study_plan": [
                {
                    "week": 1,
                    "topics": "Review foundational concepts",
                    "tasks": ["Read articles on career pathways", "Practice coding syntax"]
                }
            ]
        }

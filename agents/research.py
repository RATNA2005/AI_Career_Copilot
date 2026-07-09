from langchain_groq import ChatGroq
from backend.config import settings
from services.tavily_wrapper import search_tavily
from prompts.research_prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

def research_market(specialization: str, gaps: list = None) -> dict:
    """
    Invokes Tavily to get real-time info and uses Groq to synthesize trends.
    Falls back to mock answers if API keys are missing.
    """
    gaps_str = ", ".join(gaps) if gaps else "General study requirements"
    search_query = f"in-demand skills tools frameworks job market trends for {specialization} software engineer 2026"
    
    # 1. Search Tavily
    search_data = search_tavily(search_query)
    
    if not settings.GROQ_API_KEY:
        # Fallback summary
        mock_summary = f"""### Job Trends for {specialization} (Demo Mode)

Based on recent industry updates, here is what employers are looking for in **{specialization}**:
- **Core Stacks**: Advanced proficiency in design patterns, clean coding, and RESTful architectures.
- **Key Gaps to Close**: Focus on project complexity. Implement test coverage (PyTest/Jest) and host projects live on Vercel, Render, or AWS.
- **Looking Ahead**: AI-assisted programming is standard. Understanding Docker and basic CI/CD (GitHub Actions) sets entry-level applicants apart.
"""
        return {
            "research_summary": mock_summary,
            "sources": search_data.get("results", []),
            "domains": search_data.get("domains", [])
        }
        
    try:
        # 2. Formulate summary prompt for LLM
        llm = ChatGroq(
            temperature=0.2,
            groq_api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL
        )
        
        # Format results into readable string for LLM context
        results_list = search_data.get("results", [])
        search_ctx = ""
        for i, res in enumerate(results_list):
            search_ctx += f"[{i+1}] Title: {res['title']}\nURL: {res['url']}\nContent: {res['content']}\n\n"
            
        user_message = USER_PROMPT_TEMPLATE.format(
            specialization=specialization,
            gaps=gaps_str,
            search_results=search_ctx or "No search results retrieved."
        )
        
        messages = [
            ("system", SYSTEM_PROMPT),
            ("user", user_message)
        ]
        
        response = llm.invoke(messages)
        
        return {
            "research_summary": response.content,
            "sources": results_list,
            "domains": search_data.get("domains", [])
        }
    except Exception as e:
        return {
            "research_summary": f"Error synthesizing research results: {str(e)}",
            "sources": search_data.get("results", []),
            "domains": search_data.get("domains", [])
        }

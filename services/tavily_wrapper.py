from tavily import TavilyClient
from backend.config import settings
from typing import Dict, Any, List
import urllib.parse

def search_tavily(query: str) -> Dict[str, Any]:
    """
    Queries Tavily search engine to pull real-time industry demands, roles, and trends.
    Extracts lists of matching results and list of source domains.
    """
    if not settings.TAVILY_API_KEY:
        # Return static mock response with general CS guidance sites as fallback
        return {
            "query": query,
            "results": [
                {
                    "title": "Software Engineering Job Trends",
                    "url": "https://roadmap.sh/computer-science",
                    "content": "CS career options demand expertise in Data Structures, Algorithms, System Design, and specialization-specific stacks like React/Node.js for Web Dev or PyTorch/TensorFlow for ML."
                },
                {
                    "title": "Top Tech Skills in Demand",
                    "url": "https://www.freecodecamp.org",
                    "content": "Employers look for Git proficiency, Cloud exposure (AWS/GCP), API design (FastAPI/REST), and strong problem-solving skills on platforms like HackerRank."
                }
            ],
            "domains": ["roadmap.sh", "freecodecamp.org"],
            "warning": "TAVILY_API_KEY not configured. Showing default career sources."
        }
        
    try:
        client = TavilyClient(api_key=settings.TAVILY_API_KEY)
        response = client.search(query=query, max_results=5)
        
        results = []
        domains = set()
        for res in response.get("results", []):
            url = res.get("url", "")
            domain = ""
            if url:
                parsed_url = urllib.parse.urlparse(url)
                domain = parsed_url.netloc
                if domain.startswith("www."):
                    domain = domain[4:]
                if domain:
                    domains.add(domain)
                    
            results.append({
                "title": res.get("title", "No Title"),
                "url": url,
                "content": res.get("content", "")
            })
            
        return {
            "query": query,
            "results": results,
            "domains": list(domains)
        }
    except Exception as e:
        return {
            "query": query,
            "results": [],
            "domains": [],
            "error": f"Tavily search failed: {str(e)}"
        }

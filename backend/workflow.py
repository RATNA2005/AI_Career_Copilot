from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END

# Import the individual agent functions
from agents.profile_analyzer import analyze_profile
from agents.research import research_market
from agents.roadmap_planner import generate_roadmap_and_plan

# Define the shared state schema for our LangGraph career guidance flow
class CareerWorkflowState(TypedDict):
    user_id: int
    year: str
    specialization: str
    resume_text: str
    scraped_data: Dict[str, Any]
    
    # Internal node communication variables
    profile_analysis: Optional[Dict[str, Any]]
    research_findings: Optional[str]
    research_sources: Optional[List[Dict[str, Any]]]
    research_domains: Optional[List[str]]
    roadmap_results: Optional[Dict[str, Any]]

# Define Node 1: Profile Analyzer Agent Node
def profile_analyzer_node(state: CareerWorkflowState) -> Dict[str, Any]:
    print("--- RUNNING PROFILE ANALYZER NODE ---")
    analysis = analyze_profile(
        year=state["year"],
        specialization=state["specialization"],
        resume_text=state.get("resume_text", ""),
        scraped_data=state.get("scraped_data", {})
    )
    return {"profile_analysis": analysis}

# Define Node 2: Research Agent Node
def research_node(state: CareerWorkflowState) -> Dict[str, Any]:
    print("--- RUNNING RESEARCH NODE ---")
    analysis = state.get("profile_analysis") or {}
    gaps = analysis.get("gaps", [])
    
    research = research_market(
        specialization=state["specialization"],
        gaps=gaps
    )
    return {
        "research_findings": research.get("research_summary", ""),
        "research_sources": research.get("sources", []),
        "research_domains": research.get("domains", [])
    }

# Define Node 3: Roadmap & Study Planner Agent Node
def roadmap_planner_node(state: CareerWorkflowState) -> Dict[str, Any]:
    print("--- RUNNING ROADMAP & PLANNER NODE ---")
    roadmap = generate_roadmap_and_plan(
        user_id=state["user_id"],
        specialization=state["specialization"],
        profile_analysis=state.get("profile_analysis") or {},
        research_findings=state.get("research_findings", "")
    )
    return {"roadmap_results": roadmap}

# Initialize StateGraph
builder = StateGraph(CareerWorkflowState)

# Add nodes to graph
builder.add_node("profile_analyzer", profile_analyzer_node)
builder.add_node("research", research_node)
builder.add_node("roadmap_planner", roadmap_planner_node)

# Set up edges
builder.set_entry_point("profile_analyzer")
builder.add_edge("profile_analyzer", "research")
builder.add_edge("research", "roadmap_planner")
builder.add_edge("roadmap_planner", END)

# Compile LangGraph app
career_roadmap_workflow = builder.compile()

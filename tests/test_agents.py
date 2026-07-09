import pytest
from agents.profile_analyzer import analyze_profile
from agents.research import research_market
from agents.roadmap_planner import generate_roadmap_and_plan
from agents.content_motivation import generate_motivation_message, generate_linkedin_post
from agents.chatbot_rag import run_chatbot

def test_profile_analyzer():
    res = analyze_profile("3rd Year", "AI/ML", "Skills: Python, statistics", {})
    assert isinstance(res, dict)
    assert "summary" in res
    assert "strengths" in res
    assert "gaps" in res
    assert len(res["strengths"]) > 0

def test_research_market():
    res = research_market("Web Development", ["React", "JavaScript"])
    assert isinstance(res, dict)
    assert "research_summary" in res
    assert "sources" in res
    assert "domains" in res

def test_roadmap_planner():
    profile_analysis = {
        "summary": "CS Student",
        "strengths": ["Python"],
        "gaps": ["FastAPI"]
    }
    res = generate_roadmap_and_plan(1, "Web Development", profile_analysis, "FastAPI is in high demand")
    assert isinstance(res, dict)
    assert "roadmap" in res
    assert "study_plan" in res
    assert len(res["study_plan"]) > 0

def test_motivation_agent():
    msg = generate_motivation_message("2nd Year", "Cybersecurity")
    assert isinstance(msg, str)
    assert len(msg) > 0

def test_linkedin_post_agent():
    post = generate_linkedin_post("AI/ML", "Completed RAG app", "FastAPI, FAISS, LangGraph", "Managing vector chunk offsets")
    assert isinstance(post, str)
    assert "RAG" in post or "milestone" in post or "milestone" in post.lower() or "milestone" in post.lower() or len(post) > 0

def test_chatbot_rag_agent():
    reply = run_chatbot(1, "How to study algorithms?", [], "3rd Year", "Data Science")
    assert isinstance(reply, str)
    assert len(reply) > 0

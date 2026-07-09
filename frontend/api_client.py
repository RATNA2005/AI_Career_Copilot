import requests
import streamlit as st
import os
from typing import Dict, Any, List, Optional

# FastAPI backend base URL
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

def get_headers() -> Dict[str, str]:
    headers = {}
    if "token" in st.session_state and st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    return headers

class APIClient:
    
    # --- Authentication ---
    @staticmethod
    def signup(email: str, password: str) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/auth/signup"
        try:
            response = requests.post(url, json={"email": email, "password": password})
            return response.json()
        except Exception as e:
            return {"error": f"Connection failed: {str(e)}"}

    @staticmethod
    def login(email: str, password: str) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/auth/login"
        data = {"username": email, "password": password}
        try:
            response = requests.post(url, data=data)
            return response.json()
        except Exception as e:
            return {"error": f"Connection failed: {str(e)}"}

    @staticmethod
    def get_me() -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/auth/me"
        try:
            response = requests.get(url, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    # --- Profile ---
    @staticmethod
    def get_profile() -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/profile/me"
        try:
            response = requests.get(url, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def onboard(full_name: str, year_of_study: str, specialization: str, 
                github_url: str = "", linkedin_url: str = "", hackerrank_url: str = "") -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/profile/onboard"
        payload = {
            "full_name": full_name,
            "year_of_study": year_of_study,
            "specialization": specialization,
            "github_url": github_url or None,
            "linkedin_url": linkedin_url or None,
            "hackerrank_url": hackerrank_url or None
        }
        try:
            response = requests.post(url, json=payload, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def upload_resume(file_bytes: bytes, filename: str) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/profile/resume"
        files = {"file": (filename, file_bytes, "application/pdf")}
        try:
            response = requests.post(url, files=files, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    # --- Agents & Features ---
    @staticmethod
    def generate_roadmap() -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/roadmap"
        try:
            response = requests.post(url, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def get_weekly_progress() -> List[Dict[str, Any]]:
        url = f"{BACKEND_URL}/api/agent/weekly-progress"
        try:
            response = requests.get(url, headers=get_headers())
            if response.status_code == 200:
                return response.json()
            return []
        except Exception:
            return []

    @staticmethod
    def toggle_progress_task(week_number: int, task_id: int) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/weekly-progress/toggle"
        params = {"week_number": week_number, "task_id": task_id}
        try:
            response = requests.post(url, params=params, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def generate_custom_planner(goal: str) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/weekly-progress/generate-custom"
        params = {"goal": goal}
        try:
            response = requests.post(url, params=params, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def update_weekly_notes(week_number: int, notes: str) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/weekly-progress/notes"
        params = {"week_number": week_number, "notes": notes}
        try:
            response = requests.post(url, params=params, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def upload_document(file_bytes: bytes, filename: str) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/upload-document"
        files = {"file": (filename, file_bytes, "application/pdf")}
        try:
            response = requests.post(url, files=files, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def clear_documents() -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/clear-documents"
        try:
            response = requests.post(url, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def chatbot(query: str, session_id: str = "general_chat") -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/chatbot"
        params = {"query": query, "session_id": session_id}
        try:
            response = requests.post(url, params=params, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def get_chatbot_history(session_id: str = "general_chat") -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/chatbot/history/{session_id}"
        try:
            response = requests.get(url, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def clear_chatbot_history(session_id: str = "general_chat") -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/chatbot/clear/{session_id}"
        try:
            response = requests.post(url, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def get_motivation() -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/motivation"
        try:
            response = requests.post(url, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def generate_linkedin_post(achievement: str, technologies: str, challenges: str) -> Dict[str, Any]:
        url = f"{BACKEND_URL}/api/agent/linkedin-post"
        payload = {
            "achievement": achievement,
            "technologies": technologies,
            "challenges": challenges
        }
        try:
            response = requests.post(url, params=payload, headers=get_headers())
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def download_roadmap() -> Optional[bytes]:
        url = f"{BACKEND_URL}/api/agent/roadmap/download"
        try:
            response = requests.get(url, headers=get_headers())
            if response.status_code == 200:
                return response.content
            return None
        except Exception:
            return None

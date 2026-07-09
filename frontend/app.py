import os
import sys

# Add project root to Python PATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st

# Streamlit version compatibility patch
if not hasattr(st, "rerun"):
    st.rerun = st.experimental_rerun
if not hasattr(st, "experimental_rerun"):
    st.experimental_rerun = st.rerun

from frontend.api_client import APIClient
from frontend.components.sidebar import render_sidebar
from streamlit_cookies_controller import CookieController

cookie_controller = CookieController()

# Import individual page renderers
from frontend.dashboard_pages.home import render_home_page
from frontend.dashboard_pages.resume_review import render_resume_review_page
from frontend.dashboard_pages.github_analysis import render_github_analysis_page
from frontend.dashboard_pages.career_roadmap import render_career_roadmap_page
from frontend.dashboard_pages.study_planner import render_study_planner_page
from frontend.dashboard_pages.weekly_progress import render_weekly_progress_page
from frontend.dashboard_pages.pdf_chat import render_pdf_chat_page
from frontend.dashboard_pages.career_chatbot import render_career_chatbot_page
from frontend.dashboard_pages.linkedin_post import render_linkedin_post_page
from frontend.dashboard_pages.settings import render_settings_page

# Set up page configurations
st.set_page_config(
    page_title="AI Career Copilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium styling injection
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Architects+Daughter&display=swap');
    
    /* Apply outfit font globally */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Apply hand-drawn font for specific headers/creative blocks */
    .blueprint-title, .hand-drawn {
        font-family: 'Architects Daughter', cursive !important;
        color: #1E3A8A;
    }
    
    /* Thematic background coloring */
    .stApp {
        background-color: #F8FAFC;
    }
    
    /* Sketch-style clipboard card container */
    .clipboard-card {
        background-color: #FFFFFF;
        padding: 24px;
        border-radius: 12px;
        border: 2px dashed #94A3B8;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05);
        margin-bottom: 20px;
        position: relative;
    }
    
    /* Chalkboard style recommendations box */
    .chalkboard {
        background-color: #1E293B;
        color: #F8FAFC !important;
        padding: 20px;
        border-radius: 10px;
        border: 4px double #FFFFFF;
        font-family: 'Architects Daughter', cursive !important;
        margin-bottom: 20px;
    }
    .chalkboard p, .chalkboard h3, .chalkboard h4, .chalkboard li {
        color: #F8FAFC !important;
        font-family: 'Architects Daughter', cursive !important;
    }
    
    /* Yellow sticky post-it note */
    .postit-note {
        background-color: #FEF08A;
        border-left: 5px solid #EAB308;
        padding: 15px;
        border-radius: 4px;
        box-shadow: 2px 2px 5px rgba(0, 0, 0, 0.1);
        color: #1E293B;
        font-family: 'Architects Daughter', cursive !important;
        margin-bottom: 15px;
    }
    
    /* CSS Print media stylesheet to allow hardware printouts of task cards */
    @media print {
        /* Hide sidebar, buttons, page headers, footers and decorators */
        [data-testid="stSidebar"], 
        .stButton, 
        header, 
        footer,
        [data-testid="stDecoration"],
        [data-testid="stHeader"] {
            display: none !important;
            height: 0 !important;
            width: 0 !important;
            opacity: 0 !important;
        }
        
        /* Expand the main content region full-width */
        .block-container {
            max-width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        
        /* Flatten cards and remove shadows for print readability */
        .clipboard-card {
            border: 1px solid #000000 !important;
            box-shadow: none !important;
            border-radius: 0 !important;
            margin: 0 !important;
            padding: 10px !important;
        }
        
        .hand-drawn {
            color: #000000 !important;
        }
        
        /* Force checkbox printing */
        input[type="checkbox"] {
            -webkit-print-color-adjust: exact;
            print-color-adjust: exact;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session States
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None
if "profile" not in st.session_state:
    st.session_state.profile = None
if "logout_triggered" not in st.session_state:
    st.session_state.logout_triggered = False

# 1. Clear cookies on logout
if st.session_state.logout_triggered:
    cookie_controller.remove("auth_token")
    st.session_state.logout_triggered = False
    st.rerun()

# 2. Check browser cookies for token if session state token is None
if not st.session_state.token and not st.session_state.logout_triggered:
    saved_token = cookie_controller.get("auth_token")
    if saved_token:
        # Validate saved token
        st.session_state.token = saved_token
        user_me = APIClient.get_me()
        if user_me and "error" not in user_me:
            st.session_state.user = user_me
            profile_me = APIClient.get_profile()
            if profile_me and "error" not in profile_me:
                st.session_state.profile = profile_me
            st.rerun()
        else:
            # Token invalid, clear it
            st.session_state.token = None
            st.session_state.user = None
            st.session_state.profile = None
            cookie_controller.remove("auth_token")
            st.rerun()

def show_auth_panel():
    st.markdown(
        "<h1 style='text-align: center; color: #2563EB;'>🚀 AI Career Copilot</h1>", 
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align: center; color: #4B5563; font-size: 1.15em;'>Multi-Agent Career Guidance & Study Planning System for CS Students</p>", 
        unsafe_allow_html=True
    )
    st.write("")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        tab_login, tab_signup = st.tabs(["🔐 Sign In", "✍️ Create Account"])
        
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Registered Email Address")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Sign In to Dashboard", use_container_width=True)
                
                if submit:
                    if not email or not password:
                        st.error("Please enter email and password.")
                    else:
                        with st.spinner("Authenticating session..."):
                            response = APIClient.login(email, password)
                            if response and "access_token" in response:
                                st.session_state.token = response["access_token"]
                                
                                # Fetch user info and profile info
                                user_me = APIClient.get_me()
                                st.session_state.user = user_me
                                
                                profile_me = APIClient.get_profile()
                                if profile_me and "error" not in profile_me:
                                    st.session_state.profile = profile_me
                                else:
                                    st.session_state.profile = None
                                    
                                st.success("Authentication successful! Welcome to the dashboard.")
                                st.rerun()
                            else:
                                err = response.get("detail", "Invalid credentials. Try again.")
                                st.error(f"Login failed: {err}")
                                
        with tab_signup:
            with st.form("signup_form"):
                email = st.text_input("Email Address")
                password = st.text_input("Create Password (min 6 chars)", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                submit = st.form_submit_button("Register & Get Started", use_container_width=True)
                
                if submit:
                    if not email or not password:
                        st.error("Please fill in all details.")
                    elif password != confirm_password:
                        st.error("Passwords do not match.")
                    elif len(password) < 6:
                        st.error("Password must be at least 6 characters.")
                    else:
                        with st.spinner("Creating student account..."):
                            response = APIClient.signup(email, password)
                            if "error" not in response:
                                st.success("Account created successfully! Please sign in using the Login tab.")
                            else:
                                st.error(f"Registration failed: {response.get('detail', 'Email already in use.')}")

def main():
    if not st.session_state.token:
        show_auth_panel()
        return
        
    # Persist token to browser cookies
    cookie_controller.set("auth_token", st.session_state.token)
        
    # User is logged in.
    # 1. Sync profile check in case of onboarding
    if not st.session_state.profile:
        profile_res = APIClient.get_profile()
        if profile_res and "error" not in profile_res:
            st.session_state.profile = profile_res
            
    # 2. Render sidebar navigation
    selected_page = render_sidebar(st.session_state.profile)
    
    # 3. Route to selected page
    if selected_page == "Home":
        render_home_page()
    elif selected_page == "Resume Review":
        render_resume_review_page()
    elif selected_page == "GitHub Analysis":
        render_github_analysis_page()
    elif selected_page == "Career Roadmap":
        render_career_roadmap_page()
    elif selected_page == "Study Planner":
        render_study_planner_page()
    elif selected_page == "Weekly Progress":
        render_weekly_progress_page()
    elif selected_page == "PDF Chat (RAG)":
        render_pdf_chat_page()
    elif selected_page == "Career Chatbot":
        render_career_chatbot_page()
    elif selected_page == "LinkedIn Post Generator":
        render_linkedin_post_page()
    elif selected_page == "Settings":
        render_settings_page()

if __name__ == "__main__":
    main()

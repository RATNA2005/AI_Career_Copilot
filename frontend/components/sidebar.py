import streamlit as st
from frontend.components.widgets import render_motivation_widget, render_sources_widget

def render_sidebar(profile_data: dict = None) -> str:
    """
    Renders the dashboard sidebar navigation, user profile summary, and widgets.
    Returns the selected page name.
    """
    st.sidebar.markdown(
        "<h2 class='hand-drawn' style='text-align: center; color: #2563EB; margin-bottom: 2px;'>🛸 Career Quest</h2>", 
        unsafe_allow_html=True
    )
    st.sidebar.markdown("<p style='text-align: center; font-size: 0.9em; color: #64748B; margin-top: 0px;'>AI CS Co-Pilot</p>", unsafe_allow_html=True)
    
    # 1. User Summary Info
    if profile_data and "full_name" in profile_data:
        st.sidebar.markdown(f"👨‍🚀 **Pilot:** {profile_data['full_name']}")
        st.sidebar.markdown(f"🎯 **Sector:** `{profile_data['specialization']}`")
        st.sidebar.markdown(f"⏳ **Orbit:** {profile_data['year_of_study']}")
    else:
        st.sidebar.markdown("*Flight Onboarding Required*")
        
    st.sidebar.markdown("---")
    
    # 2. Page Navigation Options
    pages = [
        "Home", 
        "Resume Review", 
        "GitHub Analysis", 
        "Career Roadmap", 
        "Study Planner",
        "Weekly Progress",
        "PDF Chat (RAG)", 
        "Career Chatbot", 
        "LinkedIn Post Generator", 
        "Settings"
    ]
    
    # Track page selection in session state
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Home"
        
    # Get index of current page to keep selection state
    try:
        current_index = pages.index(st.session_state.current_page)
    except ValueError:
        current_index = 0
        
    selected_page = st.sidebar.radio(
        "Navigate Dashboard",
        options=pages,
        index=current_index
    )
    
    # Update page selection
    st.session_state.current_page = selected_page
    
    # 3. Persistent widgets
    render_motivation_widget()
    if profile_data:
        render_sources_widget(profile_data)
        
    # 4. Logout button
    st.sidebar.markdown("---")
    if st.sidebar.button("🔓 Logout", use_container_width=True):
        st.session_state.token = None
        st.session_state.user = None
        st.session_state.profile = None
        st.session_state.motivation = None
        st.session_state.logout_triggered = True
        st.rerun()
        
    return selected_page

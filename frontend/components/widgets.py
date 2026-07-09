import streamlit as st
from frontend.api_client import APIClient

def render_motivation_widget():
    """
    Renders the witty CS daily motivation message at the bottom of the sidebar.
    """
    # Fetch motivational quote from backend if not already stored in session state
    if "motivation" not in st.session_state or not st.session_state.motivation:
        response = APIClient.get_motivation()
        if response and "motivation_message" in response:
            st.session_state.motivation = response["motivation_message"]
        else:
            st.session_state.motivation = "Do not fear recursion. Commit early, commit often!"
            
    st.sidebar.markdown("---")
    st.sidebar.markdown("<h4 class='hand-drawn'>💡 Daily Dev Byte</h4>", unsafe_allow_html=True)
    st.sidebar.markdown(f"<div class='postit-note'>{st.session_state.motivation}</div>", unsafe_allow_html=True)

def render_sources_widget(profile_data: dict):
    """
    Renders search sources cited by the Research agent in the sidebar.
    """
    if not profile_data:
        return
        
    parsed_data = profile_data.get("parsed_profile_data")
    if not parsed_data:
        return
        
    domains = parsed_data.get("research_domains", [])
    if domains:
        st.sidebar.markdown("---")
        st.sidebar.markdown("<h4 class='hand-drawn'>🌌 Scanned Sectors</h4>", unsafe_allow_html=True)
        for domain in domains:
            st.sidebar.markdown(f"🛰️ `{domain}`")

import streamlit as st
from frontend.api_client import APIClient

def show_onboarding_form():
    st.markdown("<h2 style='color: #2563EB;'>🎓 CS Student Onboarding</h2>", unsafe_allow_html=True)
    st.markdown("Welcome! Let's set up your profile to customize your multi-agent career guidance.")
    
    with st.form("onboard_form"):
        full_name = st.text_input("Full Name", placeholder="Jane Doe")
        
        year_of_study = st.selectbox(
            "Year of Study",
            options=["1st Year", "2nd Year", "3rd Year", "4th Year", "Graduate Student"]
        )
        
        specialization = st.selectbox(
            "Target Specialization",
            options=[
                "Web Development", 
                "AI/ML", 
                "Data Science", 
                "Cybersecurity", 
                "Cloud & DevOps", 
                "Systems / Embedded",
                "Mobile Development"
            ]
        )
        
        st.markdown("### 🔗 Profile URLs (Optional)")
        st.caption("Provide public profile links for automated skill-gap scanning.")
        github_url = st.text_input("GitHub URL", placeholder="https://github.com/username")
        linkedin_url = st.text_input("LinkedIn URL", placeholder="https://linkedin.com/in/username")
        hackerrank_url = st.text_input("HackerRank URL", placeholder="https://hackerrank.com/username")
        
        submit = st.form_submit_button("🚀 Initialize Copilot Session", use_container_width=True)
        
        if submit:
            if not full_name:
                st.error("Please provide your full name.")
                return
                
            response = APIClient.onboard(
                full_name=full_name,
                year_of_study=year_of_study,
                specialization=specialization,
                github_url=github_url,
                linkedin_url=linkedin_url,
                hackerrank_url=hackerrank_url
            )
            
            if "error" not in response:
                st.success("Onboarding complete! Profile successfully created.")
                st.session_state.profile = response
                # Fetch new motivation message now that we have specialization
                st.session_state.motivation = None
                st.rerun()
            else:
                st.error(f"Onboarding failed: {response.get('error')}")

def render_home_page():
    profile = st.session_state.profile
    
    # If not onboarded, show form
    if not profile or "error" in profile or "user_id" not in profile:
        show_onboarding_form()
        return
        
    st.markdown(f"<h1 style='color: #2563EB;'>👋 Welcome, {profile['full_name']}!</h1>", unsafe_allow_html=True)
    st.markdown("### Your Multi-Agent CS Career Dashboard")
    st.markdown("Use the navigation sidebar to explore and trigger individual agents.")
    st.write("")
    
    # Check if we have parsed resume / profile analysis
    parsed_data = profile.get("parsed_profile_data")
    
    if not parsed_data:
        # Prompt user to perform Resume Review first
        st.warning("⚠️ **Profile analysis has not been populated yet.**")
        st.info("💡 **Next Step:** Go to **Resume Review** page and upload your PDF Resume. The Profile Analyzer agent will extract your skills, analyze gaps, and populate your dashboard!")
        return
        
    # Displays visual cards of strengths and gaps
    st.markdown("### 📊 AI Skill & Profile Analysis Summary")
    st.info(parsed_data.get("summary", "No profile summary available."))
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🌟 Your Strengths")
        strengths = parsed_data.get("strengths", [])
        if strengths:
            for strg in strengths:
                st.markdown(f"- **{strg}**")
        else:
            st.markdown("- *Upload resume to scan strengths*")
            
    with col2:
        st.markdown("#### 🎯 Identified Skill Gaps")
        gaps = parsed_data.get("gaps", [])
        if gaps:
            for gap in gaps:
                st.markdown(f"- 🔴 {gap}")
        else:
            st.markdown("- *Upload resume to scan gaps*")
            
    st.markdown("---")
    st.markdown("### ⚡ Quick Guide & Recommendations")
    
    if "roadmap" not in parsed_data:
        st.markdown("🧭 **Career Roadmap & Planner**: Trigger the **Career Roadmap** tab to aggregate your profile, run market trends web research, and formulate a custom 4-week study plan.")
    else:
        st.markdown("✅ **Ready to Study**: Your week-by-week study plan has been generated. Navigate to the **Weekly Progress** tab to track your tasks!")

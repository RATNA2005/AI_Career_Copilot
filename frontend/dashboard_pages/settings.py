import streamlit as st
from frontend.api_client import APIClient

def render_settings_page():
    st.markdown("<h2 style='color: #2563EB;'>⚙️ Account & Profile Settings</h2>", unsafe_allow_html=True)
    st.markdown("Update your onboarding profile credentials, target specialization, and links to your portfolios.")
    
    profile = st.session_state.profile
    if not profile or "error" in profile or "user_id" not in profile:
        st.warning("Please complete onboarding on the Home page first.")
        return
        
    st.write("")
    
    with st.form("settings_form"):
        full_name = st.text_input("Full Name", value=profile.get("full_name", ""))
        
        year_of_study = st.selectbox(
            "Year of Study",
            options=["1st Year", "2nd Year", "3rd Year", "4th Year", "Graduate Student"],
            index=["1st Year", "2nd Year", "3rd Year", "4th Year", "Graduate Student"].index(profile.get("year_of_study", "1st Year"))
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
            ],
            index=[
                "Web Development", 
                "AI/ML", 
                "Data Science", 
                "Cybersecurity", 
                "Cloud & DevOps", 
                "Systems / Embedded",
                "Mobile Development"
            ].index(profile.get("specialization", "Web Development"))
        )
        
        st.markdown("### 🔗 Portfolio URLs")
        github_url = st.text_input("GitHub URL", value=profile.get("github_url") or "")
        linkedin_url = st.text_input("LinkedIn URL", value=profile.get("linkedin_url") or "")
        hackerrank_url = st.text_input("HackerRank URL", value=profile.get("hackerrank_url") or "")
        
        submit = st.form_submit_button("💾 Save Profile Changes", use_container_width=True)
        
        if submit:
            if not full_name:
                st.error("Full name cannot be blank.")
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
                st.success("Profile updated successfully!")
                st.session_state.profile = response
                # Clear motivation to pull fresh pun based on updated settings
                st.session_state.motivation = None
                st.rerun()
            else:
                st.error(f"Failed to update profile: {response.get('error')}")
                
    st.markdown("---")
    st.markdown("### 📂 Configuration Details")
    st.write(f"- **Local Database System**: SQLite")
    st.write(f"- **Database Path**: `sqlite:///./career_copilot.db`")

import streamlit as st
from frontend.api_client import APIClient

def render_resume_review_page():
    st.markdown("<h2 style='color: #2563EB;'>📄 AI Resume Review & Parsing</h2>", unsafe_allow_html=True)
    st.markdown("Upload your PDF resume to extract skills, perform gap analysis, and fetch social profile insights.")
    
    profile = st.session_state.profile
    if not profile or "error" in profile or "user_id" not in profile:
        st.warning("Please complete onboarding on the Home page first.")
        return
        
    uploaded_file = st.file_uploader("Choose your Resume PDF", type=["pdf"])
    
    if uploaded_file is not None:
        if st.button("🔍 Parse & Analyze Profile", use_container_width=True):
            with st.spinner("Analyzing resume and scraping social profiles... (This may take 10-15 seconds)"):
                file_bytes = uploaded_file.read()
                response = APIClient.upload_resume(file_bytes, uploaded_file.name)
                
                if "error" not in response:
                    st.success("Resume successfully processed and analyzed!")
                    st.session_state.profile = response
                    # Trigger rerun to show updated details
                    st.rerun()
                else:
                    st.error(f"Analysis failed: {response.get('error')}")
                    
    parsed_data = profile.get("parsed_profile_data")
    
    if parsed_data:
        st.markdown("---")
        st.markdown("### 📋 Profile Analysis Report")
        
        # Display summary
        st.markdown(f"**AI Synthesis:** {parsed_data.get('summary')}")
        
        # Display metrics or scrape report
        st.markdown("### 🔗 Scraped Profile Reports")
        
        github_metrics = parsed_data.get("github_metrics") or {}
        linkedin_metrics = parsed_data.get("linkedin_metrics") or {}
        hackerrank_metrics = parsed_data.get("hackerrank_metrics") or {}
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**GitHub Scraper**")
            if github_metrics.get("scraped"):
                st.success(f"Username: {github_metrics.get('username')}")
                st.write(f"Public Repos: {github_metrics.get('repositories_count')}")
                st.write(f"Bio: {github_metrics.get('bio') or 'N/A'}")
            else:
                st.caption(f"Status: Not active or blocked ({github_metrics.get('error') or 'no URL'})")
                
        with col2:
            st.markdown("**LinkedIn Scraper**")
            if linkedin_metrics.get("scraped"):
                st.success(f"Username: {linkedin_metrics.get('username')}")
                st.write(f"Headline: {linkedin_metrics.get('headline')}")
            else:
                st.caption(f"Status: Not active or blocked ({linkedin_metrics.get('error') or 'no URL'})")
                
        with col3:
            st.markdown("**HackerRank Scraper**")
            if hackerrank_metrics.get("scraped"):
                st.success(f"Username: {hackerrank_metrics.get('username')}")
                st.write(f"Badges count: {len(hackerrank_metrics.get('badges', []))}")
            else:
                st.caption(f"Status: Not active or blocked ({hackerrank_metrics.get('error') or 'no URL'})")
                
        st.markdown("---")
        st.markdown("### 💡 Agent Feedback")
        st.markdown(f"**GitHub Representation:** {parsed_data.get('github_feedback')}")
        st.write("")
        st.markdown(f"**HackerRank Practice:** {parsed_data.get('hackerrank_feedback')}")
        
        # Option to show raw extracted resume text
        with st.expander("📄 View Raw Extracted Resume Text"):
            st.text(profile.get("resume_text", "No text extracted."))

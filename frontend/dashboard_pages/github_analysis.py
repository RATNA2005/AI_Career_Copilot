import streamlit as st
import pandas as pd

def render_github_analysis_page():
    st.markdown("<h2 style='color: #2563EB;'>🐙 Developer Profile Analysis</h2>", unsafe_allow_html=True)
    st.markdown("Detailed breakdown of your public GitHub activity, programming languages, and HackerRank achievements.")
    
    profile = st.session_state.profile
    if not profile or "parsed_profile_data" not in profile or not profile["parsed_profile_data"]:
        st.warning("Please upload a resume on the Resume Review page first to trigger profile scraping.")
        return
        
    parsed_data = profile["parsed_profile_data"]
    github_metrics = parsed_data.get("github_metrics") or {}
    hackerrank_metrics = parsed_data.get("hackerrank_metrics") or {}
    
    st.markdown("### 📊 Pinned Repository Analytics")
    
    if github_metrics and github_metrics.get("scraped"):
        st.markdown(f"**Bio:** {github_metrics.get('bio') or '*No bio provided*'}")
        st.markdown(f"**Total Public Repositories:** {github_metrics.get('repositories_count', 0)}")
        st.markdown(f"**Contributions Activity Summary:** {github_metrics.get('contributions', 'N/A')}")
        
        pinned_repos = github_metrics.get("pinned_repos", [])
        if pinned_repos:
            st.write("")
            st.markdown("#### Pinned Repositories List")
            for repo in pinned_repos:
                st.markdown(f"📂 **{repo['name']}** | `{repo['language']}`")
                st.caption(repo.get("description") or "No description.")
                
            # Create Langs Bar Chart
            langs = [r.get("language", "Unknown") for r in pinned_repos if r.get("language")]
            if langs:
                st.write("")
                st.markdown("#### Pinned Language Distribution")
                lang_counts = pd.Series(langs).value_counts()
                st.bar_chart(lang_counts)
        else:
            st.info("No pinned repositories found on GitHub profile page.")
    else:
        st.info("No GitHub profile scraped. Make sure your GitHub URL in Settings is set to a public profile.")
        
    st.markdown("---")
    st.markdown("### 🏆 HackerRank Badges & Skills")
    
    if hackerrank_metrics and hackerrank_metrics.get("scraped"):
        badges = hackerrank_metrics.get("badges", [])
        if badges:
            for badge in badges:
                stars = badge.get("stars", 0)
                stars_str = "⭐" * stars if stars > 0 else "Certificate"
                st.markdown(f"🏅 **{badge['badge_name']}** — {stars_str}")
        else:
            st.info("No HackerRank badges found. Log in to HackerRank and earn problem solving badges!")
    else:
        st.info("No HackerRank profile scraped. Ensure your HackerRank URL is public and correct.")

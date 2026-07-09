import streamlit as st
import os
import base64
from frontend.api_client import APIClient

def render_career_roadmap_page():
    st.markdown("<h2 class='hand-drawn' style='color: #2563EB;'>🧭 Personal Career Roadmap</h2>", unsafe_allow_html=True)
    st.markdown("Run the Multi-Agent Supervisor workflow to combine profile analysis, live web research, and database references into your long-term milestones and detailed planner.")
    
    profile = st.session_state.profile
    if not profile or "error" in profile or "user_id" not in profile:
        st.warning("Please onboard on the Home page first.")
        return
        
    st.write("")
    
    col_btn, col_dl = st.columns([2, 1])
    
    with col_btn:
        if st.button("🔄 Generate / Refresh Complete Career Roadmap", use_container_width=True, type="primary"):
            with st.spinner("Supervisor Agent coordinating analysis, real-time research, and planning... (This may take 15-20 seconds)"):
                response = APIClient.generate_roadmap()
                if "error" not in response:
                    st.sidebar.success("Career Roadmap compiled!")
                    st.session_state.profile = response
                    # Reset weekly progress in session state if cached
                    if "weekly_progress" in st.session_state:
                        del st.session_state["weekly_progress"]
                    # Reset motivation quote
                    st.session_state.motivation = None
                    st.rerun()
                else:
                    st.error(f"Generation failed: {response.get('error')}")
                    
    parsed_data = profile.get("parsed_profile_data")
    roadmap = parsed_data.get("roadmap") if parsed_data else None
    
    # Base64 Encode the tech quest doodle to bypass browser caching
    d_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "tech_mission_doodle.png"))
    doodle_html = ""
    if os.path.exists(d_path):
        with open(d_path, "rb") as f:
            b64_str = base64.b64encode(f.read()).decode()
        doodle_html = f'<img src="data:image/png;base64,{b64_str}" style="width: 100px; height: 100px; display: block; margin: auto; border-radius: 8px; border: 1px solid #E2E8F0;" />'
    
    # 2. PDF Download
    if roadmap:
        with col_dl:
            with st.spinner("Preparing PDF download..."):
                pdf_data = APIClient.download_roadmap()
                if pdf_data:
                    st.download_button(
                        label="📥 Download Roadmap PDF",
                        data=pdf_data,
                        file_name=f"career_roadmap_{profile.get('full_name', 'student').replace(' ', '_')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    
        st.markdown("---")
        
        # Styles for the timeline flowchart cards
        st.markdown("""
        <style>
            .timeline-card {
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.02);
                margin: 10px 0;
            }
            .short-timeline {
                background-color: #EFF6FF;
                border: 2px dashed #3B82F6;
            }
            .medium-timeline {
                background-color: #FFFBEB;
                border: 2px dashed #F59E0B;
            }
            .long-timeline {
                background-color: #ECFDF5;
                border: 2px dashed #10B981;
            }
            .arrow-divider {
                text-align: center;
                margin: 5px 0;
            }
        </style>
        """, unsafe_allow_html=True)

        # SVG Curved Arrow
        curved_arrow_svg = """
        <div class="arrow-divider">
            <svg viewBox="0 0 100 35" style="width: 80px; height: 35px; color: #94A3B8; fill: none; stroke: currentColor; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; margin: auto;">
                <path d="M50 2 C 50 2, 50 30, 50 30 C 50 30, 48 20, 42 24 M50 30 C 50 30, 52 20, 58 24"/>
            </svg>
        </div>
        """

        col_left_map, col_right_doodle = st.columns([4.5, 1])
        
        with col_left_map:
            st.markdown("<h3 class='hand-drawn'>🏆 Career Timeline Quest Path</h3>", unsafe_allow_html=True)
        with col_right_doodle:
            if doodle_html:
                st.markdown(doodle_html, unsafe_allow_html=True)
        
        # 1. Short-Term Card
        short_tasks = "".join([f"<li style='margin-bottom: 6px;'>🎯 {item}</li>" for item in roadmap.get("short_term", [])])
        st.markdown(f"""
        <div class="timeline-card short-timeline">
            <h4 class="hand-drawn" style="color: #1E3A8A; font-size: 1.15em; font-weight: bold; margin-bottom: 10px;">📅 Orbit Stage 1: Short-Term (0-6 months)</h4>
            <ul style="list-style-type: none; padding-left: 5px; margin: 0; color: #1E293B; font-size: 0.95em;">
                {short_tasks}
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Curved Arrow Connector
        st.markdown(curved_arrow_svg, unsafe_allow_html=True)
        
        # 2. Medium-Term Card
        med_tasks = "".join([f"<li style='margin-bottom: 6px;'>🚀 {item}</li>" for item in roadmap.get("medium_term", [])])
        st.markdown(f"""
        <div class="timeline-card medium-timeline">
            <h4 class="hand-drawn" style="color: #78350F; font-size: 1.15em; font-weight: bold; margin-bottom: 10px;">📅 Orbit Stage 2: Medium-Term (6-12 months)</h4>
            <ul style="list-style-type: none; padding-left: 5px; margin: 0; color: #1E293B; font-size: 0.95em;">
                {med_tasks}
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Curved Arrow Connector
        st.markdown(curved_arrow_svg, unsafe_allow_html=True)
        
        # 3. Long-Term Card
        long_tasks = "".join([f"<li style='margin-bottom: 6px;'>🌌 {item}</li>" for item in roadmap.get("long_term", [])])
        st.markdown(f"""
        <div class="timeline-card long-timeline">
            <h4 class="hand-drawn" style="color: #064E3B; font-size: 1.15em; font-weight: bold; margin-bottom: 10px;">📅 Orbit Stage 3: Long-Term (1-3 years)</h4>
            <ul style="list-style-type: none; padding-left: 5px; margin: 0; color: #1E293B; font-size: 0.95em;">
                {long_tasks}
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br><hr style='border: 1px dashed #CBD5E1; margin-top: 15px; margin-bottom: 25px;'>", unsafe_allow_html=True)
        
        # Display Research Findings inside Chalkboard Card
        st.markdown("<h3 class='hand-drawn'>📡 Real-Time Industry Trends</h3>", unsafe_allow_html=True)
        research_findings = parsed_data.get("research_findings", "No market research findings compiled yet.")
        
        st.markdown(f"""
        <div class="chalkboard" style="padding: 24px; border-radius: 12px; margin-bottom: 20px;">
            <h4 class="hand-drawn" style="color: #F8FAFC !important; margin-bottom: 12px;">📊 Market Research Coordinates:</h4>
            <p style="color: #F8FAFC !important; line-height: 1.6; font-size: 0.95em;">
                {research_findings.replace('\n', '<br>')}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Display referenced domains in an expandable list
        domains = parsed_data.get("research_domains", [])
        if domains:
            with st.expander("🌐 Scanned Reference Sites"):
                for d in domains:
                    st.markdown(f"- `{d}`")
    else:
        st.info("No roadmap generated yet. Click 'Generate' above to start your career synthesis!")

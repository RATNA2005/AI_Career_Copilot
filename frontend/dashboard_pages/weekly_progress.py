import streamlit as st
import os
from frontend.api_client import APIClient

def calculate_pilot_level(percentage: int) -> tuple:
    if percentage >= 90:
        return "🌌 Nebula Commander", "Ready to navigate production systems and orchestrate complex deployments!", "🏆"
    elif percentage >= 60:
        return "🛰️ Flight Lieutenant", "Securing orbits, resolving system anomalies, and deploying stable features.", "🎖️"
    elif percentage >= 30:
        return "🛸 Orbit Cadet", "Gathering coordinates, setting up compilers, and completing base modules.", "🚀"
    else:
        return "👨‍🚀 Flight Trainee", "Pre-flight checks active. Initialize your roadmap and load study guides.", "⚙️"

def render_weekly_progress_page():
    st.markdown("<h2 class='hand-drawn' style='color: #2563EB;'>🛸 Pilot Study Quest Log</h2>", unsafe_allow_html=True)
    st.markdown("Track your overall career flight completion rate, rank up your CS specialization badges, and save study logs.")
    
    profile = st.session_state.profile
    if not profile or "parsed_profile_data" not in profile or not profile["parsed_profile_data"]:
        st.warning("Please onboard and generate a Career Roadmap first to activate your quest tracker.")
        return
        
    # Fetch weekly progress list from backend
    progress_list = APIClient.get_weekly_progress()
    
    if not progress_list:
        st.info("No study tasks initialized. Go to the **Career Roadmap** page and click 'Generate complete Career Roadmap' to begin your flight quest!")
        return
        
    # 1. Calculate Overall Mission Stats
    total_tasks = 0
    completed_tasks = 0
    for week_item in progress_list:
        tasks = week_item.get("tasks", [])
        total_tasks += len(tasks)
        completed_tasks += sum(1 for t in tasks if t.get("completed"))
        
    overall_percentage = int((completed_tasks / total_tasks) * 100) if total_tasks > 0 else 0
    rank_name, rank_desc, rank_badge = calculate_pilot_level(overall_percentage)
    
    if overall_percentage == 100:
        st.balloons()
        st.markdown("""
        <div style="background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%); padding: 24px; border-radius: 12px; border: 2px dashed #10B981; text-align: center; margin-bottom: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);">
            <h2 class="hand-drawn" style="color: #064E3B; font-weight: bold; margin-bottom: 10px; font-size: 1.5em; display: flex; justify-content: center; align-items: center; gap: 8px;">
                🎉 100% Quest Completed! Nebula Commander Ranks Achieved! 🏆
            </h2>
            <p style="color: #065F46; font-size: 0.95em; margin-bottom: 15px; font-weight: 500;">
                Outstanding flying, Pilot! You have completed all weekly milestones for this coordinate syllabus.
            </p>
            <div style="background-color: rgba(255, 255, 255, 0.9); padding: 15px; border-radius: 8px; border: 1px solid #A7F3D0; text-align: left; max-width: 600px; margin: 0 auto;">
                <h4 style="color: #064E3B; font-weight: bold; margin-top: 0; margin-bottom: 8px; font-size: 0.9em; text-transform: uppercase;">⭐ Next Recommended Orbits:</h4>
                <ul style="color: #065F46; font-size: 0.85em; padding-left: 20px; margin: 0; line-height: 1.6;">
                    <li style="margin-bottom: 6px;"><b>🚀 Start Next Goal Quest:</b> Go to the <b>Study Planner</b> tab, choose/type a new goal in the sidebar, and click <b>"Generate AI Planner"</b>.</li>
                    <li style="margin-bottom: 6px;"><b>📢 Log Your Achievement:</b> Navigate to the <b>LinkedIn Post Generator</b> page to publish your study success post.</li>
                    <li><b>🖨️ Print Completed Log:</b> Print your cleared planner sheet to archive at your study table.</li>
                </ul>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # 2. Render Hero Card with Mascot Doodle
    asset_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "bug_mascot_doodle.png"))
    
    col_img, col_stats = st.columns([1, 2.5])
    with col_img:
        if os.path.exists(asset_path):
            import base64
            with open(asset_path, "rb") as img_file:
                b64_data = base64.b64encode(img_file.read()).decode()
            st.markdown(f'<div style="text-align: center;"><img src="data:image/png;base64,{b64_data}" style="width: 100%; height: auto; border-radius: 8px; border: 1px solid #CBD5E1;"/><br><span class="hand-drawn" style="font-size: 0.8em; color: #64748B;">🐞 Astronaut Debugger</span></div>', unsafe_allow_html=True)
        else:
            st.info("👾 Ready to Debug")
            
    with col_stats:
        st.markdown(f"""
        <div class='chalkboard'>
        <h3>{rank_badge} Pilot Rank: {rank_name}</h3>
        <p><b>Quest Progress:</b> {completed_tasks}/{total_tasks} Tasks Completed ({overall_percentage}%)</p>
        <p><i>"{rank_desc}"</i></p>
        </div>
        """, unsafe_allow_html=True)
        st.progress(overall_percentage / 100.0)
        
    st.markdown("---")
    
    # 3. Render week-by-week logs in tabs
    week_tabs = st.tabs([f"🛸 Sector {item['week_number']}" for item in progress_list])
    
    for idx, week_item in enumerate(progress_list):
        week_num = week_item["week_number"]
        tasks = week_item.get("tasks", [])
        notes = week_item.get("notes", "")
        
        # Extract topics
        focus_topics = "General Syllabus"
        if notes and (notes.startswith("Focus: ") or notes.startswith("Focus Area: ")):
            focus_topics = notes.replace("Focus: ", "").replace("Focus Area: ", "")
            
        with week_tabs[idx]:
            # Week statistics
            w_total = len(tasks)
            w_completed = sum(1 for t in tasks if t.get("completed"))
            w_percentage = int((w_completed / w_total) * 100) if w_total > 0 else 0
            
            st.markdown(f"### Sector {week_num}: `{focus_topics}`")
            st.markdown(f"**Completion rate:** {w_percentage}%")
            st.progress(w_percentage / 100.0)
            st.write("")
            
            # Tasks checklist inside clipboard card
            st.markdown("<div class='clipboard-card'>", unsafe_allow_html=True)
            for t in tasks:
                task_id = t.get("id")
                task_name = t.get("task", "")
                completed = t.get("completed", False)
                
                cb_key = f"quest_w{week_num}_t{task_id}"
                # Render checked task as crossed out
                label = f"~~{task_name}~~" if completed else task_name
                checked = st.checkbox(label, value=completed, key=cb_key)
                if checked != completed:
                    APIClient.toggle_progress_task(week_num, task_id)
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Post-it styled note editor
            st.markdown("<h4 class='hand-drawn'>📝 Pilot Adventure Logs (Study Notes)</h4>", unsafe_allow_html=True)
            notes_key = f"notes_w{week_num}"
            user_notes = st.text_area("Log study links, resource coordinates, or blocker anomalies here:", value=notes or "", key=notes_key, height=120)
            
            if st.button("💾 Log Coordinates", key=f"btn_notes_w{week_num}"):
                with st.spinner("Writing to mission log..."):
                    res = APIClient.update_weekly_notes(week_num, user_notes)
                    if "error" not in res:
                        st.success("Adventure coordinates saved successfully!")
                        st.rerun()
                    else:
                        st.error(f"Failed to log notes: {res.get('error')}")

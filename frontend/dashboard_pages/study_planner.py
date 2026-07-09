import streamlit as st
import os
import json
import time
import base64
from frontend.api_client import APIClient, BACKEND_URL

def render_study_planner_page():
    st.markdown("<h2 class='hand-drawn' style='color: #2563EB;'>📓 CS Study Journal & Productivity Planner</h2>", unsafe_allow_html=True)
    st.markdown("A premium, interactive digital planner built specifically for Computer Science students. Syncs automatically with local storage, tracks code streaks, and prints perfectly to A4 paper.")

    profile = st.session_state.profile
    if not profile or "parsed_profile_data" not in profile or not profile["parsed_profile_data"]:
        st.warning("Please onboard on the Home page first to activate planner features.")
        return

    # 1. Sidebar AI Quest Generator
    st.sidebar.markdown("---")
    st.sidebar.markdown("<h3 class='hand-drawn'>🤖 AI Goal Generator</h3>", unsafe_allow_html=True)
    
    predefined_goals = [
        "DSA Preparation",
        "Learning Python",
        "Learning Machine Learning & Data Science",
        "Generative AI & LLM Roadmap",
        "Placement / Job Interview Preparation",
        "Building AI Projects",
        "GATE Examination Prep",
        "Semester Exam Preparation",
        "Learning Web Development (FastAPI + React)"
    ]
    
    selected_goal = st.sidebar.selectbox("Choose study objective:", predefined_goals, key="sb_planner_goal")
    custom_goal = st.sidebar.text_input("Or type custom study objective:")
    
    target_goal = custom_goal.strip() if custom_goal.strip() else selected_goal

    if st.sidebar.button("✨ Generate AI Planner", key="btn_gen_custom_planner", use_container_width=True):
        with st.spinner(f"AI compiling 4-week coordinate branch for '{target_goal}'..."):
            res = APIClient.generate_custom_planner(target_goal)
            if "error" not in res:
                st.sidebar.success("New quest syllabus generated!")
                # Store unique timestamp to force browser client reload
                st.session_state.planner_generation_id = str(time.time())
                st.rerun()
            else:
                st.sidebar.error(f"Generation failed: {res.get('error')}")

    # 2. Fetch the current tasks from the backend database (fallback/initial state)
    progress_list = APIClient.get_weekly_progress()
    
    # Structure the database weeks into JSON for the JavaScript client
    formatted_weeks = []
    if progress_list:
        for item in progress_list:
            week_num = item["week_number"]
            tasks = item.get("tasks", [])
            notes = item.get("notes", "")
            
            focus_text = "General module objectives"
            if notes and notes.startswith("Focus: "):
                focus_text = notes[len("Focus: "):]
            elif notes and notes.startswith("Focus Area: "):
                focus_text = notes[len("Focus Area: "):]
                
            formatted_weeks.append({
                "week": week_num,
                "focus": focus_text,
                "tasks": tasks
            })
            
    # Fallback default initial tasks if database is empty
    if not formatted_weeks:
        formatted_weeks = [
            {
                "week": 1,
                "focus": "Setup & Foundations",
                "tasks": [
                    {"id": 1, "task": "Clone git repository and check branches", "priority": "High", "hours": 2, "deadline": "Day 2", "type": "GitHub", "completed": False},
                    {"id": 2, "task": "Learn programming fundamentals syntax structures", "priority": "High", "hours": 3, "deadline": "Day 4", "type": "LeetCode", "completed": False},
                    {"id": 3, "task": "Configure development IDE extensions", "priority": "Medium", "hours": 2, "deadline": "Day 6", "type": "Project", "completed": False}
                ]
            }
        ]

    # 3. Base64 Encode all local doodle assets to bypass browser caching completely
    doodles_b64 = {}
    for w in [1, 2, 3, 4]:
        d_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", f"week{w}_doodle.png"))
        if os.path.exists(d_path):
            with open(d_path, "rb") as f:
                doodles_b64[w] = base64.b64encode(f.read()).decode()
        else:
            doodles_b64[w] = ""
            
    main_d_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "tech_mission_doodle.png"))
    main_doodle_b64 = ""
    if os.path.exists(main_d_path):
        with open(main_d_path, "rb") as f:
            main_doodle_b64 = base64.b64encode(f.read()).decode()

    # Render CSS classes in parent page context to ensure everything matches
    generation_id = st.session_state.get("planner_generation_id", "default_planner_id")
    
    # 4. HTML/Tailwind SPA Code
    html_code = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Architects+Daughter&display=swap" rel="stylesheet">
        <style>
            body {{
                font-family: 'Outfit', sans-serif;
                background-color: #F8FAFC;
                color: #1E293B;
                margin: 0;
                padding: 10px;
            }}
            .hand-drawn {{
                font-family: 'Architects Daughter', cursive;
            }}
            /* Blueprint borders */
            .sketch-border {{
                border: 2px dashed #94A3B8;
            }}
            .postit {{
                background-color: #FEF08A;
                border-left: 4px solid #EAB308;
                font-family: 'Architects Daughter', cursive;
            }}
            .chalkboard {{
                background-color: #1E293B;
                color: #F8FAFC;
                border: 4px double #FFFFFF;
                font-family: 'Architects Daughter', cursive;
            }}
            
            /* Print Specifics: Fits on standard A4 */
            @media print {{
                body {{
                    background-color: #FFFFFF !important;
                    color: #000000 !important;
                    padding: 0 !important;
                    margin: 0 !important;
                }}
                .no-print {{
                    display: none !important;
                    height: 0 !important;
                    width: 0 !important;
                    margin: 0 !important;
                }}
                .print-container {{
                    display: block !important;
                    max-width: 100% !important;
                    padding: 0 !important;
                    margin: 0 !important;
                }}
                .print-page {{
                    page-break-after: always;
                    padding: 1.5cm !important;
                }}
                .print-card {{
                    border: 1px solid #000000 !important;
                    box-shadow: none !important;
                    border-radius: 0 !important;
                }}
                input[type="checkbox"] {{
                    -webkit-print-color-adjust: exact;
                    print-color-adjust: exact;
                    border: 1px solid #000 !important;
                }}
                textarea, input[type="text"] {{
                    border: none !important;
                    border-bottom: 1px dotted #000000 !important;
                    background: transparent !important;
                }}
            }}
        </style>
    </head>
    <body>
        <!-- Header Controls (Hidden on Print) -->
        <div class="no-print flex flex-wrap justify-between items-center bg-white p-4 rounded-xl shadow-sm border border-slate-200 mb-6 gap-4">
            <div class="flex items-center gap-4">
                <!-- Main Header Doodle loaded via Base64 to bust caching -->
                {f'<img src="data:image/png;base64,{main_doodle_b64}" class="w-20 h-20 rounded-lg border border-slate-200 bg-slate-50 object-contain"/>' if main_doodle_b64 else '<span>🛸</span>'}
                <div>
                    <h1 class="text-2xl font-bold text-slate-800 flex items-center gap-2">
                        CS Study Quest Journal
                    </h1>
                    <p class="text-sm text-slate-500">Track milestones, logic structures, and developer stats</p>
                </div>
            </div>
            <div class="flex items-center gap-3">
                <button onclick="window.print()" class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-medium shadow-sm transition-all flex items-center gap-2">
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-printer"><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8" rx="1"/><rect x="6" y="2" width="12" height="6" rx="1"/></svg>
                    Print Quest Log (A4)
                </button>
                <button onclick="resetToDatabaseDefaults()" class="px-3 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-sm transition-all">
                    Reset Cache
                </button>
            </div>
        </div>

        <div id="celebration-area" class="no-print"></div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            <!-- Left Side: Stats & Habit Loggers (Partially Hidden on Print) -->
            <div class="lg:col-span-1 space-y-6">
                
                <!-- Circular Quest Score Gauge -->
                <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm flex flex-col items-center">
                    <h3 class="text-sm font-semibold text-slate-600 mb-4 uppercase tracking-wider hand-drawn">Quest Completion Rate</h3>
                    <div class="relative w-36 h-36 flex items-center justify-center">
                        <!-- SVG Circular Progress Bar -->
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="40" stroke="#F1F5F9" stroke-width="8" fill="transparent" />
                            <circle id="gauge-circle" cx="50" cy="50" r="40" stroke="#4F46E5" stroke-width="8" fill="transparent" 
                                    stroke-dasharray="251.2" stroke-dashoffset="251.2" stroke-linecap="round" class="transition-all duration-500"/>
                        </svg>
                        <div class="absolute text-center">
                            <span id="gauge-pct" class="text-3xl font-extrabold text-slate-800">0%</span>
                            <p class="text-[10px] text-slate-400 uppercase tracking-widest mt-0.5 font-bold">Orbit Cleared</p>
                        </div>
                    </div>
                    
                    <div class="grid grid-cols-2 gap-4 w-full mt-6 text-center border-t border-slate-100 pt-4">
                        <div>
                            <span id="stat-completed" class="text-xl font-bold text-emerald-600">0</span>
                            <p class="text-xs text-slate-400 font-semibold">Ticked</p>
                        </div>
                        <div>
                            <span id="stat-remaining" class="text-xl font-bold text-slate-600">0</span>
                            <p class="text-xs text-slate-400 font-semibold">Remaining</p>
                        </div>
                    </div>
                </div>

                <!-- Streaks & Hours Counter (Digital Interactive Widgets) -->
                <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-4">
                    <h3 class="text-sm font-semibold text-slate-700 uppercase tracking-wider hand-drawn">Developer Quest Stats</h3>
                    
                    <!-- Coding Streak -->
                    <div class="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                        <div class="flex items-center gap-2">
                            <span class="text-xl">🔥</span>
                            <div>
                                <h4 class="text-xs font-semibold text-slate-700">Coding Streak</h4>
                                <p class="text-[10px] text-slate-400">Days writing code</p>
                            </div>
                        </div>
                        <div class="flex items-center gap-2">
                            <button onclick="changeStat('streak_coding', -1)" class="no-print w-6 h-6 bg-white border border-slate-200 hover:bg-slate-100 rounded flex items-center justify-center font-bold text-slate-600">-</button>
                            <span id="stat-streak-coding" class="text-sm font-bold text-orange-600 w-6 text-center">0</span>
                            <button onclick="changeStat('streak_coding', 1)" class="no-print w-6 h-6 bg-white border border-slate-200 hover:bg-slate-100 rounded flex items-center justify-center font-bold text-slate-600">+</button>
                        </div>
                    </div>
                    
                    <!-- Study Streak -->
                    <div class="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                        <div class="flex items-center gap-2">
                            <span class="text-xl">📚</span>
                            <div>
                                <h4 class="text-xs font-semibold text-slate-700">Study Streak</h4>
                                <p class="text-[10px] text-slate-400">Consecutive study days</p>
                            </div>
                        </div>
                        <div class="flex items-center gap-2">
                            <button onclick="changeStat('streak_study', -1)" class="no-print w-6 h-6 bg-white border border-slate-200 hover:bg-slate-100 rounded flex items-center justify-center font-bold text-slate-600">-</button>
                            <span id="stat-streak-study" class="text-sm font-bold text-indigo-600 w-6 text-center">0</span>
                            <button onclick="changeStat('streak_study', 1)" class="no-print w-6 h-6 bg-white border border-slate-200 hover:bg-slate-100 rounded flex items-center justify-center font-bold text-slate-600">+</button>
                        </div>
                    </div>
                    
                    <!-- Study Hours -->
                    <div class="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                        <div class="flex items-center gap-2">
                            <span class="text-xl">⏱️</span>
                            <div>
                                <h4 class="text-xs font-semibold text-slate-700">Study Time</h4>
                                <p class="text-[10px] text-slate-400">Total study hours completed</p>
                            </div>
                        </div>
                        <div class="flex items-center gap-2">
                            <button onclick="changeStat('hours_total', -1)" class="no-print w-6 h-6 bg-white border border-slate-200 hover:bg-slate-100 rounded flex items-center justify-center font-bold text-slate-600">-</button>
                            <span id="stat-hours-total" class="text-sm font-bold text-emerald-600 w-6 text-center">0</span>
                            <button onclick="changeStat('hours_total', 1)" class="no-print w-6 h-6 bg-white border border-slate-200 hover:bg-slate-100 rounded flex items-center justify-center font-bold text-slate-600">+</button>
                        </div>
                    </div>
                </div>

                <!-- Habit Logs (Water, Sleep) -->
                <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-5">
                    <h3 class="text-sm font-semibold text-slate-700 uppercase tracking-wider hand-drawn">Daily Orbit Hydration & Sleep</h3>
                    
                    <!-- Water Intake -->
                    <div>
                        <div class="flex justify-between text-xs font-semibold text-slate-600 mb-2">
                            <span>💧 Water Intake Tracker</span>
                            <span id="water-count">0/8 Cups</span>
                        </div>
                        <div class="flex justify-between gap-1 no-print">
                            <button id="cup-1" onclick="toggleWaterCup(1)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                            <button id="cup-2" onclick="toggleWaterCup(2)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                            <button id="cup-3" onclick="toggleWaterCup(3)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                            <button id="cup-4" onclick="toggleWaterCup(4)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                            <button id="cup-5" onclick="toggleWaterCup(5)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                            <button id="cup-6" onclick="toggleWaterCup(6)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                            <button id="cup-7" onclick="toggleWaterCup(7)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                            <button id="cup-8" onclick="toggleWaterCup(8)" class="w-8 h-8 rounded border border-slate-200 bg-slate-50 hover:bg-slate-100 flex items-center justify-center text-sm transition-all filter grayscale">🥛</button>
                        </div>
                        <div class="hidden print:block text-sm italic text-slate-500">
                            Water Goals Checklist: [ ] [ ] [ ] [ ] [ ] [ ] [ ] [ ]
                        </div>
                    </div>
                    
                    <!-- Sleep Tracker -->
                    <div>
                        <div class="flex justify-between text-xs font-semibold text-slate-600 mb-2">
                            <span>🌙 Pre-Flight Recharge (Sleep)</span>
                            <span id="sleep-label">8 hours</span>
                        </div>
                        <input id="sleep-slider" type="range" min="0" max="12" value="8" step="0.5" oninput="updateSleep(this.value)" class="w-full h-1.5 bg-slate-100 rounded-lg appearance-none cursor-pointer accent-indigo-600 no-print">
                        <div class="hidden print:block text-sm italic text-slate-500 mt-1">
                            Sleep Duration: ___________________ Hours
                        </div>
                    </div>
                </div>

            </div>

            <!-- Middle/Right: Study Task Boards (Weekly Planner) -->
            <div class="lg:col-span-2 space-y-6">
                
                <!-- Week Tab Switcher (Digital) -->
                <div class="no-print flex border-b border-slate-200 bg-white p-2 rounded-xl border border-slate-200 shadow-sm justify-between gap-1 overflow-x-auto">
                    <button id="tab-w1" onclick="switchWeek(1)" class="flex-1 py-2 px-4 text-center rounded-lg font-medium text-sm transition-all bg-indigo-50 text-indigo-700">Week 1</button>
                    <button id="tab-w2" onclick="switchWeek(2)" class="flex-1 py-2 px-4 text-center rounded-lg font-medium text-sm transition-all text-slate-600 hover:bg-slate-50">Week 2</button>
                    <button id="tab-w3" onclick="switchWeek(3)" class="flex-1 py-2 px-4 text-center rounded-lg font-medium text-sm transition-all text-slate-600 hover:bg-slate-50">Week 3</button>
                    <button id="tab-w4" onclick="switchWeek(4)" class="flex-1 py-2 px-4 text-center rounded-lg font-medium text-sm transition-all text-slate-600 hover:bg-slate-50">Week 4</button>
                </div>

                <!-- Task Board Container (Weeks print sequentially for physical format) -->
                <div id="planner-board" class="space-y-6 print-container">
                    <!-- Loaded dynamically via JavaScript -->
                </div>
                
                <!-- Daily Reflection Box -->
                <div class="bg-white p-6 rounded-xl border border-slate-200 shadow-sm print-card">
                    <h3 class="text-sm font-semibold text-slate-700 uppercase tracking-wider mb-4 hand-drawn flex items-center gap-2">
                        <span>📝</span> Daily Reflection & Notes
                    </h3>
                    
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                            <label class="text-xs font-semibold text-slate-500 block mb-1">🧠 What I learned today:</label>
                            <textarea id="reflection-learned" oninput="saveReflection('learned', this.value)" class="w-full p-2 text-sm bg-slate-50 border border-slate-200 rounded-lg h-20 resize-none focus:outline-none focus:border-indigo-600" placeholder="Type notes..."></textarea>
                        </div>
                        <div>
                            <label class="text-xs font-semibold text-slate-500 block mb-1">🎯 Tomorrow's core focus:</label>
                            <textarea id="reflection-tomorrow" oninput="saveReflection('tomorrow', this.value)" class="w-full p-2 text-sm bg-slate-50 border border-slate-200 rounded-lg h-20 resize-none focus:outline-none focus:border-indigo-600" placeholder="Type objectives..."></textarea>
                        </div>
                    </div>
                </div>

            </div>

        </div>

        <!-- Custom Javascript for Interactive state Management & Print formatting -->
        <script>
            // DB generated weeks passed from Python
            const dbWeeks = {json.dumps(formatted_weeks)};
            const generationId = "{generation_id}";
            const weeklyDoodles = {json.dumps(doodles_b64)};
            const token = "{st.session_state.token}";
            const backendUrl = "{BACKEND_URL}";

            // Default task lists
            let plannerState = {{
                generation_id: generationId,
                weeks: dbWeeks,
                streak_coding: 3,
                streak_study: 4,
                hours_total: 10,
                water: 0,
                sleep: 8,
                reflections: {{
                    learned: "",
                    tomorrow: ""
                }}
            }};

            let activeWeek = 1;

            // SVGs for task stickers based on type
            const SVGIcons = {{
                leetcode: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-amber-500"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.45 1-1 1H4v2h16v-2h-5c-.55 0-1-.45-1-1v-2.34M12 2a4 4 0 0 0-4 4v5a4 4 0 0 0 8 0V6a4 4 0 0 0-4-4z"/></svg>`,
                project: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-blue-500"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>`,
                dsa: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-emerald-500"><circle cx="12" cy="5" r="3"/><circle cx="6" cy="19" r="3"/><circle cx="18" cy="19" r="3"/><line x1="12" y1="8" x2="6" y2="16"/><line x1="12" y1="8" x2="18" y2="16"/></svg>`,
                resume: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-rose-500"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>`,
                github: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-indigo-500"><line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/></svg>`,
                interview: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-purple-500"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/></svg>`
            }};

            // Load from local storage and sync completion flags with the database
            function loadState() {{
                const cached = localStorage.getItem("cs_planner_state");
                if (cached) {{
                    const parsed = JSON.parse(cached);
                    if (parsed.generation_id === generationId) {{
                        plannerState = parsed;
                        
                        // Merge completion status from database in case they were checked elsewhere
                        if (dbWeeks && dbWeeks.length) {{
                            dbWeeks.forEach(dbW => {{
                                const stateW = plannerState.weeks.find(w => w.week === dbW.week);
                                if (stateW) {{
                                    dbW.tasks.forEach(dbT => {{
                                        const stateT = stateW.tasks.find(t => t.id === dbT.id);
                                        if (stateT) {{
                                            stateT.completed = dbT.completed;
                                        }}
                                    }});
                                }}
                            }});
                        }}
                    }} else {{
                        localStorage.setItem("cs_planner_state", JSON.stringify(plannerState));
                    }}
                }} else {{
                    localStorage.setItem("cs_planner_state", JSON.stringify(plannerState));
                }}
            }}

            function saveState() {{
                localStorage.setItem("cs_planner_state", JSON.stringify(plannerState));
                renderDashboard();
            }}

            function resetToDatabaseDefaults() {{
                localStorage.removeItem("cs_planner_state");
                window.location.reload();
            }}

            function switchWeek(weekNum) {{
                activeWeek = weekNum;
                // Update tabs active state
                for (let w = 1; w <= 4; w++) {{
                    const tabBtn = document.getElementById("tab-w" + w);
                    if (tabBtn) {{
                        if (w === weekNum) {{
                            tabBtn.className = "flex-1 py-2 px-4 text-center rounded-lg font-medium text-sm transition-all bg-indigo-50 text-indigo-700";
                        }} else {{
                            tabBtn.className = "flex-1 py-2 px-4 text-center rounded-lg font-medium text-sm transition-all text-slate-600 hover:bg-slate-50";
                        }}
                    }}
                }}
                renderDashboard();
            }}

            // Stats modification helper
            function changeStat(key, val) {{
                plannerState[key] = Math.max(0, plannerState[key] + val);
                saveState();
            }}

            // Water Tracker toggle
            function toggleWaterCup(cupNum) {{
                if (plannerState.water === cupNum) {{
                    plannerState.water = cupNum - 1;
                }} else {{
                    plannerState.water = cupNum;
                }}
                saveState();
            }}

            // Sleep range input
            function updateSleep(hours) {{
                plannerState.sleep = hours;
                saveState();
            }}

            // Reflections textareas
            function saveReflection(key, val) {{
                plannerState.reflections[key] = val;
                localStorage.setItem("cs_planner_state", JSON.stringify(plannerState));
            }}

            // Add new study task to active week
            function addNewTask(weekNum) {{
                const inputId = "new-task-input-w" + weekNum;
                const typeId = "new-task-type-w" + weekNum;
                const hoursId = "new-task-hours-w" + weekNum;
                const priorityId = "new-task-priority-w" + weekNum;
                
                const taskName = document.getElementById(inputId).value.trim();
                const taskType = document.getElementById(typeId).value;
                const taskHours = parseInt(document.getElementById(hoursId).value) || 2;
                const taskPriority = document.getElementById(priorityId).value;
                
                if (!taskName) return;
                
                const weekObj = plannerState.weeks.find(w => w.week === weekNum);
                if (weekObj) {{
                    const newId = weekObj.tasks.length ? Math.max(...weekObj.tasks.map(t => t.id)) + 1 : 1;
                    weekObj.tasks.push({{
                        id: newId,
                        task: taskName,
                        completed: false,
                        type: taskType,
                        hours: taskHours,
                        priority: taskPriority,
                        deadline: "Day " + (weekObj.tasks.length + 1)
                    }});
                    
                    document.getElementById(inputId).value = "";
                    saveState();
                }}
            }}

            // Delete study task
            function deleteTask(weekNum, taskId) {{
                const weekObj = plannerState.weeks.find(w => w.week === weekNum);
                if (weekObj) {{
                    weekObj.tasks = weekObj.tasks.filter(t => t.id !== taskId);
                    saveState();
                }}
            }}

            // Toggle single checkbox completion and sync with backend database API
            async function toggleTaskCheck(weekNum, taskId) {{
                const weekObj = plannerState.weeks.find(w => w.week === weekNum);
                if (weekObj) {{
                    const task = weekObj.tasks.find(t => t.id === taskId);
                    if (task) {{
                        task.completed = !task.completed;
                        saveState();
                        
                        // Async fetch request to toggle on the backend SQLite DB
                        try {{
                            await fetch(`${{backendUrl}}/api/agent/weekly-progress/toggle?week_number=${{weekNum}}&task_id=${{taskId}}`, {{
                                method: "POST",
                                headers: {{
                                    "Authorization": `Bearer ${{token}}`
                                }}
                            }});
                        }} catch (e) {{
                            console.error("Failed to sync checkbox state with database:", e);
                        }}
                    }}
                }}
            }}

            // Inline edit task name
            function editTaskText(weekNum, taskId, textVal) {{
                const weekObj = plannerState.weeks.find(w => w.week === weekNum);
                if (weekObj) {{
                    const task = weekObj.tasks.find(t => t.id === taskId);
                    if (task) {{
                        task.task = textVal;
                        localStorage.setItem("cs_planner_state", JSON.stringify(plannerState));
                    }}
                }}
            }}
            
            // Inline edit task metadata (hours, priority, deadline)
            function updateTaskMeta(weekNum, taskId, key, val) {{
                const weekObj = plannerState.weeks.find(w => w.week === weekNum);
                if (weekObj) {{
                    const task = weekObj.tasks.find(t => t.id === taskId);
                    if (task) {{
                        task[key] = val;
                        saveState();
                    }}
                }}
            }}

            // Core Dashboard Render Logic
            function renderDashboard() {{
                // Render stats numbers
                document.getElementById("stat-streak-coding").innerText = plannerState.streak_coding;
                document.getElementById("stat-streak-study").innerText = plannerState.streak_study;
                document.getElementById("stat-hours-total").innerText = plannerState.hours_total;
                
                // Sleep slider
                document.getElementById("sleep-slider").value = plannerState.sleep;
                document.getElementById("sleep-label").innerText = plannerState.sleep + " hours";
                
                // Water intake cups visual state
                document.getElementById("water-count").innerText = plannerState.water + "/8 Cups";
                for (let i = 1; i <= 8; i++) {{
                    const cupBtn = document.getElementById("cup-" + i);
                    if (cupBtn) {{
                        if (i <= plannerState.water) {{
                            cupBtn.classList.remove("grayscale");
                            cupBtn.classList.add("scale-110", "bg-blue-50");
                        }} else {{
                            cupBtn.classList.add("grayscale");
                            cupBtn.classList.remove("scale-110", "bg-blue-50");
                        }}
                    }}
                }}
                
                // Load reflections
                document.getElementById("reflection-learned").value = plannerState.reflections.learned || "";
                document.getElementById("reflection-tomorrow").value = plannerState.reflections.tomorrow || "";

                // Calculate progress gauges
                let totalTasks = 0;
                let completedTasks = 0;
                
                plannerState.weeks.forEach(w => {{
                    w.tasks.forEach(t => {{
                        totalTasks++;
                        if (t.completed) completedTasks++;
                    }});
                }});
                
                const percentage = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;
                
                document.getElementById("gauge-pct").innerText = percentage + "%";
                document.getElementById("stat-completed").innerText = completedTasks;
                document.getElementById("stat-remaining").innerText = totalTasks - completedTasks;
                
                // SVG circle offset calculation
                const strokeOffset = 251.2 - (251.2 * percentage) / 100;
                document.getElementById("gauge-circle").setAttribute("stroke-dashoffset", strokeOffset);

                // Celebrations & Recommendations Banner
                const celebrationArea = document.getElementById("celebration-area");
                if (percentage === 100 && totalTasks > 0) {{
                    celebrationArea.innerHTML = `
                      <div class="bg-gradient-to-r from-emerald-500 to-teal-600 p-6 rounded-xl text-white mb-6 shadow-lg border border-emerald-400 relative overflow-hidden animate-pulse">
                          <div class="absolute -right-10 -bottom-10 opacity-10 text-9xl font-bold select-none hand-drawn">100%</div>
                          <div class="relative z-10 text-center">
                              <h2 class="text-2xl font-extrabold flex justify-center items-center gap-2 hand-drawn">
                                  🎉 Quest Cleared! Nebula Commander Ranks Achieved! 🎓
                              </h2>
                              <p class="text-sm text-emerald-100 mt-2 font-medium">
                                  Outstanding work, Pilot! You have completed 100% of your weekly milestones.
                              </p>
                              <div class="bg-slate-900/40 p-4 rounded-lg border border-white/10 mt-4 text-left max-w-xl mx-auto backdrop-blur-sm">
                                  <h4 class="text-xs font-bold text-white uppercase tracking-wider mb-2 flex items-center gap-1">
                                      ⭐ Next Recommended Steps:
                                  </h4>
                                  <ul class="text-xs text-emerald-100 space-y-1.5 list-disc pl-4">
                                      <li><b class="text-white">🚀 Start Next Goal Quest:</b> Go to the sidebar, type/select a new goal (e.g. <b>"DSA Preparation"</b> or <b>"Placement Prep"</b>), and click <b>"Generate AI Planner"</b>.</li>
                                      <li><b class="text-white">📢 Log Your Achievement:</b> Navigate to the <b>LinkedIn Post Generator</b> page to announce your progress.</li>
                                      <li><b class="text-white">🖨️ Print Completed Log:</b> Print your cleared planner sheet to archive at your study table.</li>
                                  </ul>
                              </div>
                          </div>
                      </div>
                    `;
                    spawnCelebrationEmojis();
                }} else {{
                    celebrationArea.innerHTML = "";
                }}

                // Render Study Boards
                const board = document.getElementById("planner-board");
                board.innerHTML = "";
                
                // Digital view shows ONLY activeWeek. Print view shows ALL weeks sequentially!
                plannerState.weeks.forEach(wObj => {{
                    const isTabVisible = wObj.week === activeWeek;
                    const weekCompleted = wObj.tasks.length > 0 && wObj.tasks.every(t => t.completed);
                    
                    // Create week board div wrapper
                    const weekDiv = document.createElement("div");
                    weekDiv.className = `bg-white p-6 rounded-xl border border-slate-200 shadow-sm print-card ${{isTabVisible ? '' : 'no-print'}} mb-6`;
                    
                    // Left sidebar doodle block in Week Board
                    const wDoodleB64 = weeklyDoodles[wObj.week];
                    let doodleHTML = "";
                    if (wDoodleB64) {{
                        const filterStyle = weekCompleted ? "filter: grayscale(100%) opacity(40%);" : "";
                        doodleHTML = `
                            <div class="flex flex-col items-center justify-center p-3 border-r border-slate-100 pr-5 mr-3 text-center select-none no-print">
                                <img src="data:image/png;base64,${{wDoodleB64}}" style="${{filterStyle}} width: 85px; height: 85px; border-radius: 8px; border: 1px solid #E2E8F0;" />
                                <span class="hand-drawn text-[10px] font-bold mt-2 ${{weekCompleted ? 'text-emerald-600' : 'text-slate-400'}}">
                                    ${{weekCompleted ? '✅ Sector Cleared' : '📡 Active Orbit'}}
                                </span>
                            </div>
                        `;
                    }}
                    
                    // Formulate header
                    let headerHTML = `
                        <div class="flex justify-between items-center border-b border-slate-100 pb-4 mb-4">
                            <div class="flex items-center gap-3">
                                ${{doodleHTML}}
                                <div>
                                    <h2 class="text-lg font-bold text-slate-800 flex items-center gap-2 hand-drawn">
                                        🗓️ Week &nbsp;${{wObj.week}}: ${{wObj.focus}}
                                    </h2>
                                    <p class="text-xs text-slate-400 font-medium">Syllabus module targets</p>
                                </div>
                            </div>
                            <span class="hand-drawn text-xs font-semibold px-2 py-1 rounded ${{weekCompleted ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-100 text-slate-500'}}">
                                ${{weekCompleted ? '✅ Cleared' : '🛰️ Sector Active'}}
                            </span>
                        </div>
                    `;
                    
                    // Formulate add task bar (Digital Only)
                    let addTaskHTML = `
                        <div class="no-print grid grid-cols-1 md:grid-cols-4 gap-2 bg-slate-50 p-3 rounded-lg border border-slate-100 mb-4">
                            <input id="new-task-input-w${{wObj.week}}" type="text" placeholder="Add study task..." class="md:col-span-2 p-2 text-xs border border-slate-200 rounded focus:outline-none focus:border-indigo-600 bg-white">
                            <select id="new-task-type-w${{wObj.week}}" class="p-2 text-xs border border-slate-200 rounded bg-white">
                                <option value="Project">💻 Project</option>
                                <option value="LeetCode">🏆 LeetCode</option>
                                <option value="DSA">🌲 DSA</option>
                                <option value="Resume">📄 Resume</option>
                                <option value="GitHub">🐙 GitHub</option>
                                <option value="Interview">🎤 Interview</option>
                            </select>
                            <div class="flex gap-1 justify-between">
                                <input id="new-task-hours-w${{wObj.week}}" type="number" placeholder="Hrs" min="1" max="10" class="w-12 p-2 text-xs border border-slate-200 rounded text-center bg-white">
                                <select id="new-task-priority-w${{wObj.week}}" class="p-2 text-xs border border-slate-200 rounded bg-white">
                                    <option value="High">🔴 High</option>
                                    <option value="Medium">🟡 Med</option>
                                    <option value="Low">🟢 Low</option>
                                </select>
                                <button onclick="addNewTask(${{wObj.week}})" class="px-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded text-xs font-bold">+</button>
                            </div>
                        </div>
                    `;
                    
                    // Formulate Task List
                    let taskListHTML = `<div class="space-y-3 print:space-y-2">`;
                    if (wObj.tasks.length === 0) {{
                        taskListHTML += `<p class="text-xs text-slate-400 italic">No tasks created. Generate AI plan or click + above.</p>`;
                    }} else {{
                        wObj.tasks.forEach(t => {{
                            const typeLower = (t.type || "project").toLowerCase();
                            const iconSVG = SVGIcons[typeLower] || SVGIcons.project;
                            
                            // Visual priority colors
                            let priorityBadge = "";
                            if (t.priority === "High") priorityBadge = `<span class="bg-rose-100 text-rose-700 text-[9px] font-bold px-1.5 py-0.5 rounded">High</span>`;
                            else if (t.priority === "Medium") priorityBadge = `<span class="bg-amber-100 text-amber-700 text-[9px] font-bold px-1.5 py-0.5 rounded">Med</span>`;
                            else priorityBadge = `<span class="bg-emerald-100 text-emerald-700 text-[9px] font-bold px-1.5 py-0.5 rounded">Low</span>`;

                            taskListHTML += `
                                <div class="flex items-center justify-between p-3 rounded-lg border border-slate-100 hover:shadow-xs transition-all bg-white print-card ${{t.completed ? 'opacity-60 bg-slate-50' : ''}}">
                                    <div class="flex items-center gap-3 flex-1">
                                        <!-- Checkbox -->
                                        <input type="checkbox" ${{t.completed ? 'checked' : ''}} onclick="toggleTaskCheck(${{wObj.week}}, ${{t.id}})" 
                                               class="w-4 h-4 text-indigo-600 border-slate-300 rounded focus:ring-indigo-500 cursor-pointer">
                                        
                                        <!-- Visual Type Sticker Icon -->
                                        <div class="flex-shrink-0 w-8 h-8 rounded-lg bg-slate-50 border border-slate-100 flex items-center justify-center">
                                            ${{iconSVG}}
                                        </div>
                                        
                                        <!-- Text (Editable inline) -->
                                        <div class="flex-1 min-w-0">
                                            <input type="text" value="${{t.task}}" onchange="editTaskText(${{wObj.week}}, ${{t.id}}, this.value)" 
                                                   class="w-full bg-transparent border-none focus:outline-none focus:ring-0 text-sm font-semibold ${{t.completed ? 'line-through text-slate-400' : 'text-slate-700'}}" />
                                            
                                            <!-- Sub details row -->
                                            <div class="flex flex-wrap items-center gap-2 mt-1">
                                                ${{priorityBadge}}
                                                <span class="text-[10px] text-slate-400 font-bold">⏱️ ${{t.hours}} hrs</span>
                                                <span class="text-[10px] text-slate-400 font-bold">🎯 Deadline:</span>
                                                <input type="text" value="${{t.deadline || 'Day 1'}}" onchange="updateTaskMeta(${{wObj.week}}, ${{t.id}}, 'deadline', this.value)" 
                                                       class="no-print bg-transparent border-none text-[10px] text-slate-500 font-bold p-0 w-12 hover:bg-slate-50 focus:bg-slate-100 focus:outline-none rounded">
                                                <span class="hidden print:inline text-[10px] text-slate-500 font-bold">(${{t.deadline || 'Day 1'}})</span>
                                            </div>
                                        </div>
                                    </div>
                                    
                                    <!-- Delete Button (Digital Only) -->
                                    <button onclick="deleteTask(${{wObj.week}}, ${{t.id}})" class="no-print p-1.5 hover:bg-rose-50 text-slate-400 hover:text-rose-600 rounded transition-all">
                                        <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" class="lucide lucide-trash-2"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>
                                    </button>
                                </div>
                            `;
                        }});
                    }}
                    taskListHTML += `</div>`;
                    
                    // Compile week component
                    weekDiv.innerHTML = headerHTML + addTaskHTML + taskListHTML;
                    board.appendChild(weekDiv);
                }});
            }}

            // Celebrations particles generator
            function spawnCelebrationEmojis() {{
                if (window.celebrated) return;
                window.celebrated = true;
                
                const emojis = ["🚀", "🎓", "💻", "✨", "⭐", "🏆", "🔥", "🐞", "🎯", "👑"];
                for (let i = 0; i < 40; i++) {{
                    const el = document.createElement("div");
                    el.innerText = emojis[Math.floor(Math.random() * emojis.length)];
                    el.style.position = "fixed";
                    el.style.left = Math.random() * 100 + "vw";
                    el.style.bottom = "-50px";
                    el.style.fontSize = Math.random() * 20 + 20 + "px";
                    el.style.zIndex = "9999";
                    el.style.transition = "transform 3.5s ease-out, opacity 3.5s ease-out";
                    el.style.pointerEvents = "none";
                    document.body.appendChild(el);
                    
                    setTimeout(() => {{
                        el.style.transform = `translateY(-${{Math.random() * 80 + 80}}vh) rotate(${{Math.random() * 360}}deg)`;
                        el.style.opacity = "0";
                    }}, 50);
                    
                    setTimeout(() => {{
                        el.remove();
                    }}, 4000);
                }}
                
                setTimeout(() => {{
                    window.celebrated = false;
                }}, 12000);
            }}

            // Document on load trigger
            window.addEventListener("DOMContentLoaded", () => {{
                loadState();
                renderDashboard();
            }});
        </script>
    </body>
    </html>
    """
    
    # 5. Render HTML/JS SPA inside Streamlit Frame
    st.components.v1.html(html_code, height=950, scrolling=True)

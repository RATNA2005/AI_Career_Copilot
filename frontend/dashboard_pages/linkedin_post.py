import streamlit as st
from frontend.api_client import APIClient

def render_linkedin_post_page():
    st.markdown("<h2 style='color: #2563EB;'>🚀 LinkedIn Post Generator</h2>", unsafe_allow_html=True)
    st.markdown("Transform your recent project or coding milestone into a compelling LinkedIn post that highlights your technical growth and challenges overcome.")
    
    profile = st.session_state.profile
    if not profile or "error" in profile or "user_id" not in profile:
        st.warning("Please complete onboarding on the Home page first.")
        return
        
    st.write("")
    
    # Forms
    with st.form("linkedin_form"):
        achievement = st.text_area(
            "What achievement or project milestone did you reach?",
            placeholder="e.g., Finished building a compilers project that implements lexical analysis...",
            height=100
        )
        
        technologies = st.text_input(
            "What technologies or tools did you use?",
            placeholder="e.g., Python, ANTLR, LLVM, Git"
        )
        
        challenges = st.text_area(
            "What technical challenges did you face and overcome?",
            placeholder="e.g., Debugging memory leaks during token parsing, understanding AST traversal...",
            height=80
        )
        
        submit = st.form_submit_button("✍️ Generate LinkedIn Post", use_container_width=True)
        
        if submit:
            if not achievement:
                st.error("Please fill in the achievement details.")
                return
                
            with st.spinner("Synthesizing engaging copy with the Content Agent..."):
                response = APIClient.generate_linkedin_post(
                    achievement=achievement,
                    technologies=technologies,
                    challenges=challenges
                )
                
                if "error" not in response:
                    st.session_state.generated_post = response.get("linkedin_post", "")
                    st.success("Post successfully generated!")
                else:
                    st.error(f"Failed to generate post: {response.get('error')}")
                    
    # Render generated post
    if "generated_post" in st.session_state and st.session_state.generated_post:
        st.markdown("---")
        st.markdown("### 📋 Generated Post")
        
        # Display in code block so it is easy to select/copy
        st.code(st.session_state.generated_post, language="text")
        
        st.caption("💡 Tip: Copy the text block above and paste it directly into your LinkedIn share box.")

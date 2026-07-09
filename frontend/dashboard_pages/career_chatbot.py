import streamlit as st
from frontend.api_client import APIClient

def render_career_chatbot_page():
    st.markdown("<h2 style='color: #2563EB;'>🤖 Conversational Career Coach</h2>", unsafe_allow_html=True)
    st.markdown("Ask general questions about career preparation, resume-building tips, interview structures, or coding advice.")
    
    profile = st.session_state.profile
    if not profile or "error" in profile or "user_id" not in profile:
        st.warning("Please complete onboarding on the Home page first.")
        return
        
    session_id = "general_chat"
    
    # 1. Fetch History
    history_res = APIClient.get_chatbot_history(session_id)
    chat_history = []
    if "message_history" in history_res:
        chat_history = history_res["message_history"]
        
    col_clear, _ = st.columns([1, 3])
    with col_clear:
        if chat_history:
            if st.button("🗑️ Clear Conversation", key="clear_gen_chat_btn", use_container_width=True):
                APIClient.clear_chatbot_history(session_id)
                st.rerun()
                
    st.write("")
    
    # 2. Render messages
    for msg in chat_history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        with st.chat_message(role):
            st.markdown(content)
            
    # 3. Chat Input
    user_input = st.chat_input("Ask me anything (e.g. 'How should I prepare for a software internship?')")
    
    if user_input:
        # Show user message instantly
        with st.chat_message("user"):
            st.markdown(user_input)
            
        with st.spinner("Thinking..."):
            reply = APIClient.chatbot(user_input, session_id=session_id)
            if "error" not in reply:
                st.rerun()
            else:
                st.error(f"Chatbot failed: {reply.get('error')}")

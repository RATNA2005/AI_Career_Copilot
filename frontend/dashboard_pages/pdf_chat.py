import streamlit as st
from frontend.api_client import APIClient

def render_pdf_chat_page():
    st.markdown("<h2 style='color: #2563EB;'>💬 PDF Chat & RAG Search</h2>", unsafe_allow_html=True)
    st.markdown("Upload your curriculum syllabus, course guidelines, or study materials. Ask questions and get answers grounded directly in the text of your uploaded documents.")
    
    profile = st.session_state.profile
    if not profile or "error" in profile or "user_id" not in profile:
        st.warning("Please complete onboarding on the Home page first.")
        return
        
    # --- 1. Document Upload & Management ---
    col1, col2 = st.columns([2, 1])
    with col1:
        uploaded_doc = st.file_uploader("Upload syllabus or guide (PDF)", type=["pdf"], key="syllabus_uploader")
        if uploaded_doc is not None:
            if st.button("📥 Index Document", use_container_width=True):
                with st.spinner("Reading PDF and index-embedding with FAISS..."):
                    file_bytes = uploaded_doc.read()
                    res = APIClient.upload_document(file_bytes, uploaded_doc.name)
                    if "error" not in res:
                        st.success(res.get("message", "Document successfully indexed!"))
                    else:
                        st.error(f"Upload failed: {res.get('error')}")
                        
    with col2:
        st.write("")
        st.write("")
        if st.button("🗑️ Clear Indexed Documents", use_container_width=True):
            with st.spinner("Clearing user index..."):
                res = APIClient.clear_documents()
                if "error" not in res:
                    st.success("Successfully cleared all documents from FAISS store.")
                else:
                    st.error(f"Failed to clear FAISS store: {res.get('error')}")
                    
    st.markdown("---")
    st.markdown("### 💬 Syllabus / Guide Chat Room")
    
    # Session identifier
    session_id = "pdf_chat"
    
    # 2. Fetch history
    history_res = APIClient.get_chatbot_history(session_id)
    chat_history = []
    if "message_history" in history_res:
        chat_history = history_res["message_history"]
        
    # Draw clear chat history button
    if chat_history:
        if st.button("Clear Chat History", key="clear_pdf_chat_btn"):
            APIClient.clear_chatbot_history(session_id)
            st.rerun()
            
    # Render messages
    for msg in chat_history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        with st.chat_message(role):
            st.markdown(content)
            
    # Chat Input
    user_input = st.chat_input("Ask a question about your uploaded syllabi...")
    
    if user_input:
        # Show user message instantly
        with st.chat_message("user"):
            st.markdown(user_input)
            
        with st.spinner("Analyzing document references and formulating answer..."):
            reply = APIClient.chatbot(user_input, session_id=session_id)
            
            if "error" not in reply:
                st.rerun()
            else:
                st.error(f"Chatbot failed: {reply.get('error')}")

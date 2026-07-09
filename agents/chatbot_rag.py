from langchain_groq import ChatGroq
from backend.config import settings
from services.faiss_embeddings import search_user_index
from prompts.chatbot_prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

def run_chatbot(user_id: int, query: str, history: list, year: str, specialization: str) -> str:
    """
    Runs the Conversational Chatbot/RAG agent. 
    Queries the user's FAISS index to find context, and invokes Groq Llama 3 with full history.
    """
    # 1. Search FAISS index for query-relevant segments
    docs = search_user_index(user_id, query, k=3)
    
    rag_context = ""
    if docs:
        rag_context = "\n---\n".join([f"Source Document: {doc.metadata.get('source', 'Uploaded doc')}\nContent: {doc.page_content}" for doc in docs])
    else:
        rag_context = "No relevant context found in uploaded career documents."

    if not settings.GROQ_API_KEY:
        # Provide clean, readable mock response incorporating document search
        doc_mention = f" (using search hits from your uploads: {[doc.metadata.get('source') for doc in docs]})" if docs else ""
        return f"""👋 Hello! I am your **AI Career Copilot** (Demo Mode).

I see you are a **{year}** student specializing in **{specialization}**.
{f"I searched your uploaded files and found: **{rag_context[:100]}...**" if docs else "You can upload course syllabi, resumes, or study guides in the PDF Chat page to search them."}

*Note: GROQ_API_KEY is not configured in the backend `.env`. To unlock full dynamic AI capabilities, please set the key. In the meantime, feel free to navigate through the dashboard features!*
"""

    try:
        llm = ChatGroq(
            temperature=0.4,
            groq_api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL
        )
        
        # Build message history chain
        messages = [("system", SYSTEM_PROMPT)]
        
        # Load sliding history to prevent token issues (limit to last 6 messages)
        recent_history = history[-6:] if len(history) > 6 else history
        for msg in recent_history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role in ["user", "assistant"]:
                messages.append((role, content))
                
        # Append the new user message with RAG context
        user_formatted = USER_PROMPT_TEMPLATE.format(
            year=year,
            specialization=specialization,
            context=rag_context,
            query=query
        )
        messages.append(("user", user_formatted))
        
        response = llm.invoke(messages)
        return response.content.strip()
    except Exception as e:
        return f"Error executing chatbot assistant: {str(e)}"

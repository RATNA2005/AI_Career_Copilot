import os
import shutil
from typing import List, Dict, Any
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Directory where user indexes are stored
VECTOR_STORE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "vector_store"))

_embeddings = None

def get_embeddings():
    global _embeddings
    if _embeddings is None:
        # Load lightweight local sentence-transformers model
        _embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
    return _embeddings

def get_user_index_path(user_id: int) -> str:
    return os.path.join(VECTOR_STORE_DIR, f"user_{user_id}_faiss")

def add_text_to_index(user_id: int, text: str, filename: str) -> bool:
    """
    Chunks, embeds, and saves text into the user's isolated FAISS vector database.
    """
    if not text.strip():
        return False
        
    try:
        os.makedirs(VECTOR_STORE_DIR, exist_ok=True)
        
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = text_splitter.split_text(text)
        
        # Create Documents
        documents = [
            Document(page_content=chunk, metadata={"source": filename, "user_id": user_id})
            for chunk in chunks
        ]
        
        embeddings = get_embeddings()
        index_path = get_user_index_path(user_id)
        
        if os.path.exists(index_path):
            # Load existing and add new docs
            db = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
            db.add_documents(documents)
            db.save_local(index_path)
        else:
            # Create new index
            db = FAISS.from_documents(documents, embeddings)
            db.save_local(index_path)
            
        return True
    except Exception as e:
        print(f"Error adding to index for user {user_id}: {str(e)}")
        return False

def search_user_index(user_id: int, query: str, k: int = 4) -> List[Document]:
    """
    Performs similarity search in the user's isolated FAISS index.
    """
    index_path = get_user_index_path(user_id)
    if not os.path.exists(index_path):
        return []
        
    try:
        embeddings = get_embeddings()
        db = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
        return db.similarity_search(query, k=k)
    except Exception as e:
        print(f"Error searching FAISS for user {user_id}: {str(e)}")
        return []

def clear_user_index(user_id: int) -> bool:
    """
    Deletes the user's FAISS index directory.
    """
    index_path = get_user_index_path(user_id)
    if os.path.exists(index_path):
        try:
            shutil.rmtree(index_path)
            return True
        except Exception as e:
            print(f"Error deleting index for user {user_id}: {str(e)}")
            return False
    return True

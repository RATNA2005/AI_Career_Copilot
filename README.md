# AI Career Copilot 🚀

AI Career Copilot is a Multi-Agent Career Guidance and study planning system designed specifically for Computer Science students. It helps students identify technical skills, discover gap requirements for their desired specializations, conduct real-time trend research, schedule a 4-week actionable study planner, track progress, and converse with an advisor chatbot backed by syllabus uploads.

---

## 🏗️ Architecture & Agent Routing

The application utilizes a hybrid execution pattern where **simple single-purpose tasks run directly**, while **complex multi-agent tasks are coordinated by a Supervisor Agent**:

```mermaid
graph TD
    User([CS Student]) -->|Interacts| UI[Streamlit Dashboard]
    UI -->|API Requests| API[FastAPI Backend]
    
    subgraph Agents [Agent Subsystem]
        Supervisor[Supervisor Agent / LangGraph]
        Analyzer[Profile Analyzer Agent]
        Research[Research Agent]
        Roadmap[Roadmap & Planner Agent]
        Content[Content & Motivation Agent]
        Chatbot[Chatbot / RAG Agent]
    end
    
    API -->|Direct Invocation| Content
    API -->|Direct Invocation| Chatbot
    
    API -->|Orchestrated Job| Supervisor
    Supervisor -->|Step 1| Analyzer
    Supervisor -->|Step 2| Research
    Supervisor -->|Step 3| Roadmap
    
    subgraph Data [Data & Search Layers]
        DB[(SQLite / PostgreSQL)]
        FAISS[(FAISS Vector Store)]
        Tavily[Tavily Search API]
    end
    
    Analyzer -.->|Parses resume & Scrapes Profiles| DB
    Research -.->|Queries live trends| Tavily
    Roadmap -.->|Retrieves guides/syllabi| FAISS
    Chatbot -.->|Retrieves context| FAISS
    Chatbot -.->|Saves history| DB
```

### Routing Mechanisms
1. **Direct Routing**: Features like *LinkedIn Post Generation* or *Career Chatbot* directly call their corresponding single-purpose agent (e.g. `Content & Motivation Agent` or `Chatbot/RAG Agent`) to minimize LLM inference overhead and optimize latency.
2. **Supervisor Routing (LangGraph)**: The *Career Roadmap* page invokes the **Supervisor Agent**. The Supervisor executes a compiled LangGraph state workflow:
   - **Step 1**: Runs the `Profile Analyzer Agent` on parsed resume details + scraped GitHub/LinkedIn/HackerRank data to detect strengths and gaps.
   - **Step 2**: Feeds the gaps to the `Research Agent` to query live industry trend expectations using Tavily.
   - **Step 3**: Passes the cumulative findings to the `Roadmap & Planner Agent` to generate the week-by-week study goals and long-term milestones.

---

## 🛠️ Tech Stack
- **Backend API**: Python, FastAPI, Uvicorn, SQLAlchemy
- **Frontend App**: Streamlit
- **Agent Frameworks**: LangChain, LangGraph
- **Inference & Embeddings**: Groq API (Llama-3 models), HuggingFace (`sentence-transformers/all-MiniLM-L6-v2`)
- **Storage**: SQLite (with SQLAlchemy, fully compatible with PostgreSQL) and FAISS
- **Utilities**: PyMuPDF (PDF Parser), ReportLab (PDF Writer), requests & BeautifulSoup (Scrapers)

---

## 🚀 Quick Start Guide

### 1. Clone & Set Up Workspace
Ensure Python 3.9+ is installed. Navigate to the project root and create a virtual environment:
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```
Ensure you set:
- `GROQ_API_KEY`: Fetch from Groq Console.
- `TAVILY_API_KEY`: Fetch from Tavily Console.
*(Note: If API keys are omitted, the agents automatically run in **Demo/Mock Mode** using pre-configured local career schemas, so you can still test the user interface immediately).*

### 4. Running Backend Server
Start the FastAPI server (it will automatically initialize the local SQLite database file `career_copilot.db` on startup):
```bash
python -m backend.app
# OR: uvicorn backend.app:app --reload --port 8000
```
- Access API documentation at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 5. Running Frontend Dashboard
Open a new terminal and activate the virtual environment, then start Streamlit:
```bash
streamlit run frontend/app.py
```
- Open your browser to: [http://localhost:8501](http://localhost:8501)
- Create an account using the **Create Account** tab, Sign In, and complete the Student Onboarding!

---

## 🧪 Running Automated Tests
Run unit and integration tests using `pytest` to verify routing, database CRUD, scraping metrics, and LLM mock fallbacks:
```bash
pytest -v
```

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import engine, Base
from backend.routes import auth_routes, profile_routes, agent_routes

# Initialize all database tables (SQLite creates the file automatically)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Career Copilot API",
    description="Multi-agent career planning system for CS students backed by LangChain, LangGraph, and Groq.",
    version="1.0.0"
)

# Enable CORS for frontend cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include endpoint routes
app.include_router(auth_routes.router)
app.include_router(profile_routes.router)
app.include_router(agent_routes.router)

@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "system": "AI Career Copilot Backend API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=True)

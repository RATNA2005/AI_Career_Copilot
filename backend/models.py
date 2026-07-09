import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from backend.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    profile = relationship("Profile", uselist=False, back_populates="user", cascade="all, delete-orphan")
    weekly_progress = relationship("WeeklyProgress", back_populates="user", cascade="all, delete-orphan")
    chat_history = relationship("ChatHistory", back_populates="user", cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    full_name = Column(String, nullable=False)
    year_of_study = Column(String, nullable=False)  # e.g., "1st Year", "2nd Year", etc.
    specialization = Column(String, nullable=False)  # e.g., "AI/ML", "Web Development", "Cybersecurity"
    github_url = Column(String, nullable=True)
    linkedin_url = Column(String, nullable=True)
    hackerrank_url = Column(String, nullable=True)
    resume_text = Column(Text, nullable=True)
    
    # Store analyzed results: strengths, gaps, scraped summaries, etc.
    parsed_profile_data = Column(JSON, nullable=True)
    
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="profile")


class WeeklyProgress(Base):
    __tablename__ = "weekly_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    week_number = Column(Integer, nullable=False)
    
    # tasks structure: [{"id": 1, "task": "Learn FastAPI", "completed": false}, ...]
    tasks = Column(JSON, nullable=False, default=list)
    notes = Column(Text, nullable=True)
    
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="weekly_progress")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(String, index=True, nullable=False)  # e.g. "general_chat", "pdf_chat"
    
    # message_history structure: [{"role": "user"/"assistant", "content": "text"}]
    message_history = Column(JSON, nullable=False, default=list)
    
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="chat_history")

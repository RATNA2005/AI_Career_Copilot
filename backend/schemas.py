from pydantic import BaseModel, EmailStr, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- User Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

# --- Token Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# --- Profile Schemas ---
class ProfileCreate(BaseModel):
    full_name: str
    year_of_study: str
    specialization: str
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    hackerrank_url: Optional[str] = None

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    year_of_study: Optional[str] = None
    specialization: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    hackerrank_url: Optional[str] = None
    resume_text: Optional[str] = None
    parsed_profile_data: Optional[Dict[str, Any]] = None

class ProfileResponse(BaseModel):
    user_id: int
    full_name: str
    year_of_study: str
    specialization: str
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    hackerrank_url: Optional[str] = None
    resume_text: Optional[str] = None
    parsed_profile_data: Optional[Dict[str, Any]] = None
    updated_at: datetime

    class Config:
        from_attributes = True

# --- Weekly Progress Schemas ---
class WeeklyProgressTask(BaseModel):
    id: int
    task: str
    completed: bool

class WeeklyProgressCreate(BaseModel):
    week_number: int
    tasks: List[WeeklyProgressTask]
    notes: Optional[str] = None

class WeeklyProgressUpdate(BaseModel):
    tasks: Optional[List[WeeklyProgressTask]] = None
    notes: Optional[str] = None

class WeeklyProgressResponse(BaseModel):
    id: int
    user_id: int
    week_number: int
    tasks: List[Dict[str, Any]]
    notes: Optional[str] = None
    updated_at: datetime

    class Config:
        from_attributes = True

# --- Chat Schemas ---
class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatHistoryResponse(BaseModel):
    session_id: str
    message_history: List[ChatMessage]
    updated_at: datetime

    class Config:
        from_attributes = True

class ChatHistoryUpdate(BaseModel):
    message_history: List[ChatMessage]

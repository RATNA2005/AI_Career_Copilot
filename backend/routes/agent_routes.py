from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Response, Query
from sqlalchemy.orm import Session
from backend.database import get_db
from backend import models, schemas, auth
from services.pdf_parser import extract_text_from_pdf
from services.scrapers import scrape_all_profiles
from services.pdf_writer import generate_roadmap_pdf
from services.faiss_embeddings import add_text_to_index, clear_user_index
from agents.supervisor import execute_supervisor_roadmap
from agents.content_motivation import generate_motivation_message, generate_linkedin_post
from agents.chatbot_rag import run_chatbot
from typing import List, Dict, Any, Optional

router = APIRouter(prefix="/api/agent", tags=["agent"])

@router.post("/roadmap", response_model=schemas.ProfileResponse)
def generate_roadmap(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=400, detail="Please onboard and save your profile first.")
        
    try:
        # 1. Scrape social profiles (or load existing)
        scraped_data = scrape_all_profiles(
            github_url=profile.github_url,
            linkedin_url=profile.linkedin_url,
            hackerrank_url=profile.hackerrank_url
        )
        
        # 2. Run LangGraph Multi-Agent Supervisor workflow
        workflow_output = execute_supervisor_roadmap(
            user_id=current_user.id,
            year=profile.year_of_study,
            specialization=profile.specialization,
            resume_text=profile.resume_text or "",
            scraped_data=scraped_data
        )
        
        # 3. Save roadmap outputs back into profile JSON field (assign new dict reference so SQLAlchemy detects change)
        profile.parsed_profile_data = {
            **(profile.parsed_profile_data or {}),
            "roadmap": workflow_output.get("roadmap_results", {}).get("roadmap", {}),
            "research_findings": workflow_output.get("research_findings", ""),
            "research_domains": workflow_output.get("research_domains", []),
            "study_plan_raw": workflow_output.get("roadmap_results", {}).get("study_plan", [])
        }
        
        # 4. Populate/Reset WeeklyProgress database tasks
        study_plan = workflow_output.get("roadmap_results", {}).get("study_plan", [])
        if study_plan:
            # Clear old tasks first
            db.query(models.WeeklyProgress).filter(models.WeeklyProgress.user_id == current_user.id).delete()
            
            for week_data in study_plan:
                week_num = week_data.get("week", 1)
                topics = week_data.get("topics", "Focus Area")
                tasks = week_data.get("tasks", [])
                
                formatted_tasks = []
                for idx, task_name in enumerate(tasks):
                    formatted_tasks.append({
                        "id": idx + 1,
                        "task": task_name,
                        "completed": False
                    })
                    
                new_week = models.WeeklyProgress(
                    user_id=current_user.id,
                    week_number=week_num,
                    tasks=formatted_tasks,
                    notes=f"Focus: {topics}"
                )
                db.add(new_week)
                
        db.commit()
        db.refresh(profile)
        return profile
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Supervisor workflow failed: {str(e)}")

@router.get("/weekly-progress", response_model=List[schemas.WeeklyProgressResponse])
def get_weekly_progress(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    progress_list = db.query(models.WeeklyProgress).filter(
        models.WeeklyProgress.user_id == current_user.id
    ).order_by(models.WeeklyProgress.week_number).all()
    return progress_list

@router.post("/weekly-progress/toggle")
def toggle_progress_task(
    week_number: int,
    task_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    week = db.query(models.WeeklyProgress).filter(
        models.WeeklyProgress.user_id == current_user.id,
        models.WeeklyProgress.week_number == week_number
    ).first()
    
    if not week:
        raise HTTPException(status_code=404, detail=f"Weekly plan for Week {week_number} not found.")
        
    tasks = list(week.tasks)
    found = False
    for task in tasks:
        if task.get("id") == task_id:
            task["completed"] = not task.get("completed", False)
            found = True
            break
            
    if not found:
        raise HTTPException(status_code=404, detail="Task not found in this week's plan.")
        
    from sqlalchemy.orm.attributes import flag_modified
    week.tasks = [dict(t) for t in tasks]
    flag_modified(week, "tasks")
    db.commit()
    return {"message": "Task updated successfully", "tasks": week.tasks}

@router.post("/weekly-progress/notes")
def update_weekly_notes(
    week_number: int,
    notes: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    week = db.query(models.WeeklyProgress).filter(
        models.WeeklyProgress.user_id == current_user.id,
        models.WeeklyProgress.week_number == week_number
    ).first()
    
    if not week:
        raise HTTPException(status_code=404, detail=f"Weekly plan for Week {week_number} not found.")
        
    week.notes = notes
    db.commit()
    return {"message": "Notes updated successfully", "notes": week.notes}

@router.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Uploads course guide/syllabus PDF and embeds it into the user's isolated FAISS vector index.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF document uploads are accepted.")
        
    try:
        pdf_bytes = await file.read()
        text = extract_text_from_pdf(pdf_bytes)
        
        success = add_text_to_index(
            user_id=current_user.id,
            text=text,
            filename=file.filename
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Embedding parser failed to index document content.")
            
        return {"message": f"Successfully indexed {file.filename} into FAISS vector store."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/clear-documents")
def clear_documents(current_user: models.User = Depends(auth.get_current_user)):
    success = clear_user_index(current_user.id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to clear index.")
    return {"message": "All uploaded documents successfully cleared from FAISS store."}

@router.post("/chatbot", response_model=schemas.ChatHistoryResponse)
def chat_with_agent(
    query: str,
    session_id: str = Query("general_chat", description="chat session identifier (e.g. general_chat or pdf_chat)"),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    year = profile.year_of_study if profile else "Unknown Year"
    specialization = profile.specialization if profile else "General CS"
    
    # 1. Fetch or create chat session
    chat_session = db.query(models.ChatHistory).filter(
        models.ChatHistory.user_id == current_user.id,
        models.ChatHistory.session_id == session_id
    ).first()
    
    if not chat_session:
        chat_session = models.ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            message_history=[]
        )
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)
        
    history = list(chat_session.message_history)
    
    # 2. Append User message
    history.append({"role": "user", "content": query})
    
    # 3. Call Chatbot/RAG Agent
    bot_reply = run_chatbot(
        user_id=current_user.id,
        query=query,
        history=history[:-1], # pass previous history excluding the current query
        year=year,
        specialization=specialization
    )
    
    # 4. Append Assistant message
    history.append({"role": "assistant", "content": bot_reply})
    
    # Update DB
    chat_session.message_history = history
    db.commit()
    db.refresh(chat_session)
    return chat_session

@router.get("/chatbot/history/{session_id}", response_model=schemas.ChatHistoryResponse)
def get_chat_history(
    session_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    chat_session = db.query(models.ChatHistory).filter(
        models.ChatHistory.user_id == current_user.id,
        models.ChatHistory.session_id == session_id
    ).first()
    
    if not chat_session:
        chat_session = models.ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            message_history=[]
        )
        db.add(chat_session)
        db.commit()
        db.refresh(chat_session)
        
    return chat_session

@router.post("/chatbot/clear/{session_id}")
def clear_chat_history(
    session_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    chat_session = db.query(models.ChatHistory).filter(
        models.ChatHistory.user_id == current_user.id,
        models.ChatHistory.session_id == session_id
    ).first()
    
    if chat_session:
        chat_session.message_history = []
        db.commit()
        
    return {"message": f"Chat history for session {session_id} has been cleared."}

@router.post("/motivation")
def get_motivation(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    year = profile.year_of_study if profile else "1st Year"
    specialization = profile.specialization if profile else "General Computer Science"
    
    message = generate_motivation_message(year, specialization)
    return {"motivation_message": message}

@router.post("/linkedin-post")
def create_linkedin_post(
    achievement: str,
    technologies: str,
    challenges: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    specialization = profile.specialization if profile else "Software Engineering"
    
    post = generate_linkedin_post(specialization, achievement, technologies, challenges)
    return {"linkedin_post": post}

@router.get("/roadmap/download")
def download_roadmap(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile or not profile.parsed_profile_data:
        raise HTTPException(status_code=400, detail="Roadmap has not been generated yet. Please trigger generation first.")
        
    parsed_data = profile.parsed_profile_data
    roadmap = parsed_data.get("roadmap", {})
    study_plan = parsed_data.get("study_plan_raw", [])
    
    # Generate PDF bytes
    pdf_bytes = generate_roadmap_pdf(
        student_name=profile.full_name,
        specialization=profile.specialization,
        year=profile.year_of_study,
        roadmap=roadmap,
        study_plan=study_plan
    )
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=career_roadmap_{profile.full_name.replace(' ', '_')}.pdf"
        }
    )

@router.post("/weekly-progress/generate-custom")
def generate_custom_planner(
    goal: str = Query(..., description="The student learning goal"),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=400, detail="Please onboard first.")
        
    from agents.custom_planner import generate_custom_study_plan
    
    plan_dict = generate_custom_study_plan(goal)
    weeks_data = plan_dict.get("weeks", [])
    
    # 1. Clear old progress
    db.query(models.WeeklyProgress).filter(models.WeeklyProgress.user_id == current_user.id).delete()
    
    # 2. Write new progress tasks
    for week_item in weeks_data:
        week_num = week_item.get("week", 1)
        focus = week_item.get("focus", "Study Module")
        tasks = week_item.get("tasks", [])
        
        # Save tasks list directly (includes id, task, completed, priority, hours, deadline, type)
        new_week = models.WeeklyProgress(
            user_id=current_user.id,
            week_number=week_num,
            tasks=tasks,
            notes=f"Focus: {focus}"
        )
        db.add(new_week)
        
    # 3. Update parsed_profile_data under the profile model to sync the study_plan_raw field
    profile_json = profile.parsed_profile_data or {}
    
    # Transform Weeks JSON to study_plan_raw structure for compatibility
    study_plan_raw = []
    for week_item in weeks_data:
        study_plan_raw.append({
            "week": week_item.get("week"),
            "topics": week_item.get("focus"),
            "tasks": [t.get("task") for t in week_item.get("tasks", [])]
        })
    
    profile.parsed_profile_data = {
        **profile_json,
        "study_plan_raw": study_plan_raw
    }
    
    db.commit()
    db.refresh(profile)
    return {"message": "Custom planner generated successfully", "weeks": weeks_data}


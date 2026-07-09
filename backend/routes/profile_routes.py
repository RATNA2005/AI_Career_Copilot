from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from backend.database import get_db
from backend import models, schemas, auth
from services.pdf_parser import extract_text_from_pdf
from services.scrapers import scrape_all_profiles
from agents.profile_analyzer import analyze_profile
import json

router = APIRouter(prefix="/api/profile", tags=["profile"])

@router.get("/me", response_model=schemas.ProfileResponse)
def get_my_profile(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found. Please complete onboarding first.")
    return profile

@router.post("/onboard", response_model=schemas.ProfileResponse)
def onboard_student(
    profile_data: schemas.ProfileCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Check if profile already exists
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    
    if profile:
        # Update existing
        profile.full_name = profile_data.full_name
        profile.year_of_study = profile_data.year_of_study
        profile.specialization = profile_data.specialization
        profile.github_url = profile_data.github_url
        profile.linkedin_url = profile_data.linkedin_url
        profile.hackerrank_url = profile_data.hackerrank_url
    else:
        # Create new
        profile = models.Profile(
            user_id=current_user.id,
            full_name=profile_data.full_name,
            year_of_study=profile_data.year_of_study,
            specialization=profile_data.specialization,
            github_url=profile_data.github_url,
            linkedin_url=profile_data.linkedin_url,
            hackerrank_url=profile_data.hackerrank_url
        )
        db.add(profile)
        
    # Flush changes so that profile has URLs updated before passing to scraper
    db.flush()
    
    # Scrape Social profile URLs immediately
    scraped_data = scrape_all_profiles(
        github_url=profile.github_url,
        linkedin_url=profile.linkedin_url,
        hackerrank_url=profile.hackerrank_url
    )
    
    # Trigger profile analyzer agent
    resume_text = profile.resume_text or ""
    analysis_results = analyze_profile(
        year=profile.year_of_study,
        specialization=profile.specialization,
        resume_text=resume_text,
        scraped_data=scraped_data
    )
    
    # Add scraping logs into the analysis results structure for transparency
    analysis_results["github_metrics"] = scraped_data.get("github", {})
    analysis_results["linkedin_metrics"] = scraped_data.get("linkedin", {})
    analysis_results["hackerrank_metrics"] = scraped_data.get("hackerrank", {})
    
    profile.parsed_profile_data = analysis_results
        
    db.commit()
    db.refresh(profile)
    return profile

@router.post("/resume", response_model=schemas.ProfileResponse)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Check if file is PDF
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF resume files are accepted.")
        
    profile = db.query(models.Profile).filter(models.Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found. Please onboard first.")
        
    try:
        # 1. Parse PDF text
        pdf_bytes = await file.read()
        resume_text = extract_text_from_pdf(pdf_bytes)
        
        # 2. Scrape Social profile URLs
        scraped_data = scrape_all_profiles(
            github_url=profile.github_url,
            linkedin_url=profile.linkedin_url,
            hackerrank_url=profile.hackerrank_url
        )
        
        # 3. Trigger profile analyzer agent
        analysis_results = analyze_profile(
            year=profile.year_of_study,
            specialization=profile.specialization,
            resume_text=resume_text,
            scraped_data=scraped_data
        )
        
        # Add scraping logs into the analysis results structure for transparency
        analysis_results["github_metrics"] = scraped_data.get("github", {})
        analysis_results["linkedin_metrics"] = scraped_data.get("linkedin", {})
        analysis_results["hackerrank_metrics"] = scraped_data.get("hackerrank", {})
        
        # 4. Save to Profile
        profile.resume_text = resume_text
        profile.parsed_profile_data = analysis_results
        
        db.commit()
        db.refresh(profile)
        return profile
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to process resume: {str(e)}")

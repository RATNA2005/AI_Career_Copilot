import random
from langchain_groq import ChatGroq
from backend.config import settings
from prompts.motivation_prompts import (
    MOTIVATION_SYSTEM_PROMPT, 
    MOTIVATION_USER_PROMPT_TEMPLATE,
    LINKEDIN_SYSTEM_PROMPT,
    LINKEDIN_USER_PROMPT_TEMPLATE
)

# Preset CS tech-humor motivational quotes as local fallbacks
FUN_CS_QUOTES = [
    "Remember: there are 10 types of people in the world. Those who understand binary, and those who don't. Keep learning!",
    "Bugs are just features waiting to be refactored. Keep writing code, one commit at a time!",
    "Even your computer takes a coffee break (garbage collection). Don't forget to recharge your batteries today!",
    "Programming is 10% writing code and 90% understanding why the code you wrote isn't working. Keep debugging!",
    "Do not fear recursion. To understand recursion, you must first understand recursion.",
    "A clean compile on the first try is suspicious. Embrace the errors, they make you a better engineer!",
    "Your potential is O(2^n). Let's work on optimization today!",
    "Git commit, git push, git conquer. Your career branch is merging to main soon!"
]

def generate_motivation_message(year: str, specialization: str) -> str:
    """
    Generates a witty daily motivational message with CS puns.
    """
    if not settings.GROQ_API_KEY:
        return random.choice(FUN_CS_QUOTES)
        
    try:
        llm = ChatGroq(
            temperature=0.8, # Slightly higher temperature for creativity
            groq_api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL
        )
        
        user_msg = MOTIVATION_USER_PROMPT_TEMPLATE.format(
            year=year,
            specialization=specialization
        )
        
        messages = [
            ("system", MOTIVATION_SYSTEM_PROMPT),
            ("user", user_msg)
        ]
        
        response = llm.invoke(messages)
        return response.content.strip()
    except Exception:
        return random.choice(FUN_CS_QUOTES)

def generate_linkedin_post(specialization: str, achievement: str, technologies: str, challenges: str) -> str:
    """
    Generates a professional LinkedIn post based on student achievement metrics.
    """
    if not settings.GROQ_API_KEY:
        # Fallback post structure
        return f"""🚀 Proud to share a new learning milestone!

Recently, I've been focusing on **{specialization}** and completed a challenging task:
💻 *Achievement:* {achievement}

In the process, I worked with some core technologies including:
🛠️ *Stack:* {technologies}

Facing hurdles like:
⚠️ *Challenge:* {challenges}
It taught me the value of perseverance, debugging, and systematic testing. Ready for the next project!

#ComputerScience #Learning #SoftwareEngineering #{specialization.replace(" ", "").replace("/", "")}"""

    try:
        llm = ChatGroq(
            temperature=0.7,
            groq_api_key=settings.GROQ_API_KEY,
            model_name=settings.GROQ_MODEL
        )
        
        user_msg = LINKEDIN_USER_PROMPT_TEMPLATE.format(
            achievement=achievement,
            technologies=technologies,
            challenges=challenges,
            specialization=specialization
        )
        
        messages = [
            ("system", LINKEDIN_SYSTEM_PROMPT),
            ("user", user_msg)
        ]
        
        response = llm.invoke(messages)
        return response.content.strip()
    except Exception as e:
        return f"Error generating post: {str(e)}"

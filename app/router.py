from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.security import OAuth2PasswordBearer
from main_agent import urban_planning_agent
import os
from typing import Optional
import uuid
from dotenv import load_dotenv
load_dotenv()

router = APIRouter()

@router.post("/urban-planner")
def urban_planning(prompt: str, session_id: Optional[str] = None):
    """
    POST /urban-planner
    - If session_id is provided, reuse it for memory continuity.
    - Otherwise, create a new session and return it in response.
    """
    if session_id is None:
        session_id = str(uuid.uuid4())

    response = urban_planning_agent(prompt, session_id=session_id)
    
    return {
        "session_id": session_id,
        "response": response
    }
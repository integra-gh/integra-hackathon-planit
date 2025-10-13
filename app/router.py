from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.security import OAuth2PasswordBearer
from main_agent import urban_planning_agent
import os
from dotenv import load_dotenv
load_dotenv()

router = APIRouter()

@router.post("/urban-planner")
def urban_planning(prompt: str):
    return urban_planning_agent(prompt)
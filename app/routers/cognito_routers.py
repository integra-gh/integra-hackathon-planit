import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer

from app.functions.cognito_fun import logout, sign_in
from models import User

load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
REGION = os.getenv("REGION")
SECRET = os.getenv("CLIENT_SECRET")

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@router.post("/signin")
async def signin(user: User):
    return await sign_in(user)


@router.post("/logout")
async def signout(token: str = Depends(oauth2_scheme)):
    return await logout(token)

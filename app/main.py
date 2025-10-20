from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import HTMLResponse

from routers.cognito_routers import router as cognito_router
from routers.main_router import router as urban_planning_router

load_dotenv()

app = FastAPI()

app.include_router(cognito_router, prefix="/auth", tags=["Cognito Authentication"])
app.include_router(urban_planning_router, tags=["Urban Planner"])

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"],  
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse)
async def root():
    return "Welcome to FASTAPI"

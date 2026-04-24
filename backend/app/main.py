from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import interview
import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="AI Interview Platform",
    description="Day 3 Backend API with Gemini Evaluation",
    version="0.3.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(interview.router)


@app.on_event("startup")
async def startup_event():
    """Check API keys on startup"""
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    
    startup_messages = []
    
    if not gemini_api_key:
        startup_messages.append("⚠️  GEMINI_API_KEY not configured. Answer evaluation will use fallback scoring.")
    else:
        startup_messages.append("✓ Gemini API key configured for answer evaluation.")
    
    if not openrouter_api_key:
        startup_messages.append("⚠️  OPENROUTER_API_KEY not configured. Question generation will use fallback phrasing.")
    else:
        startup_messages.append("✓ OpenRouter API key configured for question generation.")
    
    if not gemini_api_key and not openrouter_api_key:
        logger.warning("⚠️  WARNING: No API keys configured. The app will run but use only fallback responses.")
    
    for msg in startup_messages:
        if "⚠️" in msg:
            logger.warning(msg)
        else:
            logger.info(msg)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    gemini_status = "configured" if os.getenv("GEMINI_API_KEY") else "not configured"
    return {
        "status": "ok",
        "message": "AI Interview Platform is running",
        "version": "Day 3 with Gemini",
        "gemini": gemini_status
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

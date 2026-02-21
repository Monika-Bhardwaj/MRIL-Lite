from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
import os
from dotenv import load_dotenv
load_dotenv()

# Ensure the root directory is in the PYTHONPATH so we can import 'core' and 'schemas'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.report_generator import generate_report
from schemas.report_schema import FinalReport

app = FastAPI(
    title="MRIL-Lite API",
    description="Meta-Review Intelligence Layer - Hackathon MVP",
    version="1.0.0"
)

class EvaluationRequest(BaseModel):
    manuscript: str

@app.post("/evaluate", response_model=FinalReport)
async def evaluate_manuscript(request: EvaluationRequest):
    if not request.manuscript or len(request.manuscript.strip()) < 50:
        raise HTTPException(status_code=400, detail="Manuscript too short or empty")
        
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="MISSING API KEY: You must insert your actual Groq API Key into the d:/MRIL-Lite/mril-lite/.env file!")
        
    try:
        report = generate_report(request.manuscript)
        return report
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "rate" in error_msg.lower():
            raise HTTPException(status_code=429, detail="GROQ API RATE LIMIT EXCEEDED: You have hit the API rate limit for Groq. Please wait a moment and try again.")
        raise HTTPException(status_code=500, detail=error_msg)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "MRIL-Lite API is running"}

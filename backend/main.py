from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
import logging
from .agent import WebsiteAgent

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="py-agent-site-builder",
    description="AI-powered website generator using Gemini",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend)
try:
    app.mount("/static", StaticFiles(directory="frontend"), name="static")
except RuntimeError:
    logger.warning("Frontend directory not found, skipping static mount")


# Pydantic models
class GenerateRequest(BaseModel):
    instruction: str = Field(..., description="Natural language instruction for website generation")
    project_name: str = Field(..., description="Name of the project to generate")
    use_gemini: Optional[bool] = Field(True, description="Whether to use Gemini or template fallback")
    
    class Config:
        json_schema_extra = {
            "example": {
                "instruction": "Create a website for a calculator",
                "project_name": "calculator-app",
                "use_gemini": True
            }
        }


class GenerateResponse(BaseModel):
    success: bool
    project_name: Optional[str] = None
    project_path: Optional[str] = None
    files: Optional[List[str]] = None
    plan: Optional[Dict[str, Any]] = None
    previews: Optional[Dict[str, str]] = None
    timestamp: Optional[str] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    llm_available: Dict[str, bool]
    timestamp: str


# Initialize agent (will be created per request to allow different configurations)
def get_agent(use_gemini: bool = True) -> WebsiteAgent:
    """Factory function to create agent instances"""
    return WebsiteAgent(use_gemini=use_gemini)


@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint redirects to docs"""
    return {
        "message": "Welcome to py-agent-site-builder API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    from datetime import datetime
    from .llm import GeminiAdapter, TemplateAdapter
    
    # Check LLM availability
    gemini = GeminiAdapter()
    template = TemplateAdapter()
    
    return HealthResponse(
        status="ok",
        llm_available={
            "gemini": gemini.is_available(),
            "template": template.is_available()
        },
        timestamp=datetime.now().isoformat()
    )


@app.post("/generate", response_model=GenerateResponse)
async def generate_website(request: GenerateRequest):
    """
    Generate a complete website from a natural language instruction.
    
    This endpoint:
    1. Takes an instruction (e.g., "create a calculator website")
    2. Plans what files to create
    3. Generates content using Gemini or templates
    4. Writes files to generated/<project_name>/
    5. Returns the result with file previews
    """
    logger.info(f"Received generate request: {request.instruction}")
    
    # Validate and sanitize project name (prevent directory traversal) - BEFORE try block
    import re
    project_name = request.project_name.strip().replace(" ", "-").lower()
    
    # Only allow alphanumeric characters and hyphens
    if not re.match(r'^[a-z0-9-]+$', project_name):
        raise HTTPException(
            status_code=400, 
            detail="Invalid project name. Only lowercase letters, numbers, and hyphens allowed."
        )
    
    # Reject path traversal attempts (redundant with regex, but defense in depth)
    if ".." in project_name or "/" in project_name or "\\" in project_name:
        raise HTTPException(
            status_code=400,
            detail="Invalid project name. Path traversal not allowed."
        )
    
    # Ensure minimum length
    if len(project_name) < 1:
        raise HTTPException(status_code=400, detail="Project name cannot be empty")
    
    try:
        # Create agent
        agent = get_agent(use_gemini=request.use_gemini if request.use_gemini is not None else True)
        
        # Generate website
        result = agent.generate(
            instruction=request.instruction,
            project_name=project_name
        )
        
        # Return response
        if result.get("success"):
            return GenerateResponse(**result)
        else:
            return GenerateResponse(
                success=False,
                error=result.get("error", "Unknown error occurred"),
                timestamp=result.get("timestamp")
            )
            
    except Exception as e:
        logger.error(f"Error in generate endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/projects")
async def list_projects():
    """List all generated projects"""
    from pathlib import Path
    
    generated_dir = Path("generated")
    if not generated_dir.exists():
        return {"projects": []}
    
    projects = [
        {
            "name": p.name,
            "path": str(p),
            "files": [f.name for f in p.iterdir() if f.is_file()]
        }
        for p in generated_dir.iterdir()
        if p.is_dir()
    ]
    
    return {"projects": projects}


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=404,
        content={"error": "Not found", "path": str(request.url)}
    )


@app.exception_handler(500)
async def server_error_handler(request: Request, exc: Exception):
    logger.error(f"Server error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=5000,
        reload=True
    )

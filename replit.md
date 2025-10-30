# py-agent-site-builder

## Overview
A Python-powered, agentic, GenAI-driven website generator that creates complete website codebases from natural language instructions. Users can simply describe the website they want (e.g., "create a calculator", "build a todo app"), and the system generates all necessary files including HTML, CSS, JavaScript, and backend stubs.

## Purpose
This project demonstrates how AI agents can automate web development by:
- Understanding natural language instructions
- Planning website architecture
- Generating complete, functional code
- Managing file operations and backups
- Providing instant previews

## Current State
The project is fully functional with:
- FastAPI backend with generation endpoints
- Gemini AI integration with template fallback
- Vanilla JavaScript frontend
- Comprehensive test suite
- Full documentation

## Recent Changes
- **2025-10-30**: Initial project creation
  - Implemented backend with FastAPI, agent loop, and LLM adapters
  - Created frontend with vanilla JavaScript
  - Added template system for offline operation
  - Implemented file generation and backup system
  - Added comprehensive tests and documentation

## Project Architecture

### Backend (`backend/`)
- **main.py**: FastAPI application with endpoints:
  - `POST /generate` - Generate websites from instructions
  - `GET /health` - Health check and LLM availability
  - `GET /projects` - List generated projects
  
- **agent.py**: Core agent loop that:
  - Plans what files to create
  - Generates content using LLM adapters
  - Writes files with backup system
  - Logs all operations
  
- **llm.py**: LLM abstraction layer with:
  - `LLM` base class
  - `GeminiAdapter` for AI generation
  - `TemplateAdapter` for offline fallback
  - Built-in templates for common website types

### Frontend (`frontend/`)
- **index.html**: Web interface for submitting instructions
- **app.js**: Handles API calls and result display
- **style.css**: Modern, responsive styling

### Output
- `generated/<project_name>/` - Generated website files
- `logs/agent.log` - Generation logs
- `last_run_result.json` - Most recent result
- `last_error.log` - Error details

## User Preferences
- Language: Python 3.11
- Framework: FastAPI for backend
- Frontend: Vanilla JavaScript (no frameworks)
- AI: Google Gemini with template fallback
- Testing: pytest

## Development

### Running the Server
The workflow is configured to run:
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 5000 --reload
```

### Accessing the Application
- Frontend: Available via Replit webview
- API Docs: Available at `/docs`
- Health Check: Available at `/health`

### Testing
```bash
pytest tests/ -v
```

### Environment Variables
- `GEMINI_API_KEY` (optional) - For AI generation, falls back to templates if not set

## Dependencies
- fastapi - Web framework
- uvicorn - ASGI server
- pydantic - Data validation
- jinja2 - Template engine
- google-generativeai - Gemini SDK (optional)
- pytest - Testing framework

## Key Features
1. **Dual-mode Generation**: AI-powered with Gemini or deterministic templates
2. **File Backup**: Automatic backups before overwriting
3. **Live Preview**: Instant iframe preview of generated sites
4. **Multiple Templates**: Calculator, todo app, landing page, generic
5. **Comprehensive Logging**: Detailed logs for debugging
6. **RESTful API**: Clean, documented endpoints

## File Organization
```
py-agent-site-builder/
├── backend/          # Python backend
├── frontend/         # Vanilla JS frontend
├── tests/           # Test suite
├── generated/       # Output directory
├── logs/            # Log files
├── README.md        # User documentation
└── DEV_GUIDE.md     # Developer guide
```

## Next Steps for Users
1. Access the frontend via webview
2. Enter instruction (e.g., "create a calculator website")
3. Specify project name
4. Click "Generate Website"
5. View generated files and live preview

## Technical Notes
- All core logic in Python (no TypeScript)
- Frontend uses vanilla JavaScript only
- Gemini 1.5 Flash model for AI generation
- Template fallback ensures offline functionality
- FastAPI runs on port 5000 for Replit webview
- CORS enabled for frontend access

## Architecture Decisions
- **Agent Pattern**: Separates planning, generation, and file writing
- **Adapter Pattern**: Abstracts LLM implementation for easy swapping
- **Template Fallback**: Ensures reliability without API dependency
- **Backup System**: Prevents data loss during regeneration
- **Stateless API**: Each request is independent

## Generated Website Structure
Each generated project includes:
- `index.html` - Main HTML structure
- `style.css` - Responsive styling
- `app.js` - Interactive functionality
- `README.md` - Project documentation
- `backend.py` - API stub (if backend requested)

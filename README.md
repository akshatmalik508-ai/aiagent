# py-agent-site-builder

A Python-powered, agentic, GenAI-driven website generator that creates complete website codebases from natural language instructions.

## 🚀 Features

- **AI-Powered Generation**: Uses Google Gemini AI to intelligently generate websites
- **Template Fallback**: Works offline with deterministic templates when AI is unavailable
- **Complete Codebases**: Generates HTML, CSS, JavaScript, and backend stubs
- **FastAPI Backend**: Modern Python async API
- **Vanilla JavaScript Frontend**: No frameworks, no build step required
- **Multiple Templates**: Calculator, Todo App, Landing Page, and more

## 📋 Requirements

- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic
- Jinja2
- google-generativeai (optional, for Gemini integration)
- pytest (for testing)

## 🔧 Setup

### 1. Install Dependencies

Dependencies are already installed via Replit's package management.

### 2. Configure Environment

Set your Gemini API key (optional - will use template fallback if not provided):

```bash
export GEMINI_API_KEY=your_api_key_here
```

Or use Replit Secrets to set `GEMINI_API_KEY`.

### 3. Run the Server

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 5000 --reload
```

The server will start on port 5000 and the frontend will be accessible via the Replit webview.

## 📖 Usage

### Web Interface

1. Open the frontend in your browser (Replit webview or `http://0.0.0.0:5000/static/index.html`)
2. Enter an instruction like:
   - "Create a calculator website"
   - "Build a todo app"
   - "Make a landing page for a bakery"
3. Enter a project name
4. Click "Generate Website"
5. View your generated website with live preview!

### API Endpoints

#### POST /generate

Generate a complete website from a natural language instruction.

**Request:**
```json
{
  "instruction": "create a website for a calculator",
  "project_name": "my-calculator",
  "use_gemini": true
}
```

**Response:**
```json
{
  "success": true,
  "project_name": "my-calculator",
  "project_path": "generated/my-calculator",
  "files": ["index.html", "style.css", "app.js", "README.md"],
  "plan": {...},
  "previews": {...},
  "timestamp": "2025-10-30T..."
}
```

#### GET /health

Check API and LLM availability.

**Response:**
```json
{
  "status": "ok",
  "llm_available": {
    "gemini": true,
    "template": true
  },
  "timestamp": "2025-10-30T..."
}
```

#### GET /projects

List all generated projects.

**Response:**
```json
{
  "projects": [
    {
      "name": "my-calculator",
      "path": "generated/my-calculator",
      "files": ["index.html", "style.css", "app.js"]
    }
  ]
}
```

## 📁 Project Structure

```
py-agent-site-builder/
├── backend/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── agent.py         # Agent loop and generation logic
│   └── llm.py           # LLM adapters (Gemini, Template)
├── frontend/
│   ├── index.html       # Web interface
│   ├── app.js           # Frontend JavaScript
│   └── style.css        # Styling
├── tests/
│   ├── __init__.py
│   └── test_generate.py # Integration tests
├── templates/           # Template files (built into llm.py)
├── generated/           # Generated websites go here
├── logs/
│   └── agent.log        # Generation logs
├── README.md
└── DEV_GUIDE.md
```

## 🧪 Testing

Run tests:

```bash
pytest tests/ -v
```

## 📝 Generated Files

When you generate a website, files are created in `generated/<project_name>/`:

- `index.html` - Main HTML file
- `style.css` - Stylesheet
- `app.js` - JavaScript functionality
- `README.md` - Project documentation
- `backend.py` - Backend stub (if API requested)

## 🔄 Backup System

Before overwriting existing files, the system automatically creates backups:
- Format: `<filename>.bak.YYYYMMDD_HHMMSS`
- Example: `index.html.bak.20251030_143022`

## 🗄️ Output Files

- `last_run_result.json` - Result of the most recent generation
- `last_error.log` - Error details if generation fails
- `logs/agent.log` - Comprehensive generation logs

## 🎯 Example Instructions

Try these instructions:

1. **Calculator**: "Create a calculator website with basic operations"
2. **Todo App**: "Build a todo list application with add/delete features"
3. **Landing Page**: "Make a landing page for a bakery with hero section"
4. **Portfolio**: "Create a portfolio website for a developer"
5. **Quiz App**: "Build a quiz application with multiple choice questions"

## 🤖 How It Works

1. **User Input**: Natural language instruction received
2. **Planning**: Agent determines which files to create
3. **Generation**: 
   - Uses Gemini AI if API key available
   - Falls back to templates if offline
4. **File Writing**: Creates files in `generated/<project_name>/`
5. **Response**: Returns file list, previews, and plan
6. **Logging**: Writes detailed logs for debugging

## 🔑 Environment Variables

- `GEMINI_API_KEY` - Google Gemini API key (optional)

## 📚 Documentation

See [DEV_GUIDE.md](DEV_GUIDE.md) for:
- Agent architecture
- Adding new templates
- Swapping between Gemini and Template adapters
- Extending functionality

## 🛠️ Tech Stack

- **Backend**: Python 3.11, FastAPI, Uvicorn
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **AI**: Google Gemini 1.5 Flash
- **Testing**: Pytest

## 📄 License

MIT License

## 👤 Author

Generated by py-agent-site-builder

---

**Note**: This project runs in Replit and is optimized for the Replit environment.

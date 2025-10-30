# Developer Guide

## Architecture Overview

The py-agent-site-builder follows an agentic architecture where an agent orchestrates the website generation process using either AI or templates.

## System Flow

```
User Input → FastAPI → Agent → LLM Adapter → File Generation → Response
                 ↓                   ↓
              Planning           GeminiAdapter / TemplateAdapter
                 ↓                   ↓
            File Writing        Content Generation
```

### Detailed Flow

1. **Input Processing**
   - User submits instruction via frontend
   - FastAPI validates and sanitizes input
   - Request forwarded to WebsiteAgent

2. **Planning Phase**
   - Agent analyzes instruction
   - Determines required files (HTML, CSS, JS, etc.)
   - Creates generation plan with metadata

3. **Generation Phase**
   - For each file in plan:
     - Agent calls appropriate LLM adapter
     - Content generated based on instruction
     - Content parsed and formatted

4. **File Writing Phase**
   - Creates backup of existing files (if any)
   - Writes new files to `generated/<project_name>/`
   - Logs all operations

5. **Response Phase**
   - Creates file previews
   - Writes result to `last_run_result.json`
   - Returns JSON response to frontend

## LLM Adapters

### Base LLM Class

```python
class LLM(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        pass
```

### GeminiAdapter

**Purpose**: Uses Google Gemini API for intelligent code generation

**Initialization**:
```python
adapter = GeminiAdapter(api_key="your_key")
# or
adapter = GeminiAdapter()  # Uses GEMINI_API_KEY env var
```

**Availability**: Checks if API key is set and SDK is installed

**Generation**: Sends prompts to Gemini and returns generated code

**Error Handling**: Raises RuntimeError if API call fails

### TemplateAdapter

**Purpose**: Provides offline fallback using deterministic templates

**Initialization**:
```python
adapter = TemplateAdapter()  # No configuration needed
```

**Availability**: Always returns `True`

**Template Selection**: Keywords in instruction determine template:
- "calculator" → Calculator template
- "todo" / "task" → Todo app template
- "landing" / "homepage" → Landing page template
- Default → Generic website template

**Template Format**:
```
# HTML
<html content>

# CSS
<css content>

# JavaScript
<js content>
```

## Agent Loop

The `WebsiteAgent` class orchestrates the generation:

### Key Methods

#### `__init__(use_gemini: bool = True)`
- Initializes LLM adapter
- Creates output directories
- Sets up logging

#### `_create_plan(instruction: str, project_name: str) -> Dict`
- Analyzes instruction
- Determines files to create
- Adds backend.py if API keywords detected
- Returns plan dictionary

#### `_generate_file_content(filename: str, instruction: str, project_name: str) -> str`
- Routes to template or AI generation
- Returns file content as string

#### `_generate_from_template(filename: str, instruction: str, project_name: str) -> str`
- Gets full template from adapter
- Parses template for specific file
- Returns extracted content

#### `_generate_from_ai(filename: str, instruction: str, project_name: str) -> str`
- Creates file-specific prompts
- Calls Gemini API
- Returns generated content

#### `generate(instruction: str, project_name: str) -> Dict`
- Main method that orchestrates entire flow
- Returns result dictionary

## Adding New Templates

### Step 1: Add Template Method

In `backend/llm.py`, add a new method to `TemplateAdapter`:

```python
def _get_quiz_template(self) -> str:
    return """
# HTML
<!DOCTYPE html>
...

# CSS
...

# JavaScript
...
"""
```

### Step 2: Register Template

Update the `__init__` method:

```python
self.templates = {
    "calculator": self._get_calculator_template(),
    "todo": self._get_todo_template(),
    "landing": self._get_landing_template(),
    "quiz": self._get_quiz_template(),  # Add this
    "default": self._get_default_template()
}
```

### Step 3: Add Keyword Detection

Update the `generate` method:

```python
if "calculator" in prompt_lower:
    template_key = "calculator"
elif "quiz" in prompt_lower:  # Add this
    template_key = "quiz"
...
```

## Swapping Between Adapters

### Method 1: Via API Request

```json
{
  "instruction": "create a calculator",
  "project_name": "my-calc",
  "use_gemini": false  // Use templates instead
}
```

### Method 2: Via Agent Initialization

```python
# Use Gemini
agent = WebsiteAgent(use_gemini=True)

# Use Templates
agent = WebsiteAgent(use_gemini=False)
```

### Method 3: Automatic Fallback

If Gemini is unavailable, the system automatically falls back to templates:

```python
def _initialize_llm(self) -> LLM:
    if self.use_gemini:
        gemini = GeminiAdapter()
        if gemini.is_available():
            return gemini
        else:
            logger.warning("Falling back to TemplateAdapter")
            return TemplateAdapter()
    else:
        return TemplateAdapter()
```

## File Backup System

Before overwriting files, backups are created:

```python
def _backup_existing_file(self, filepath: Path):
    if filepath.exists():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = filepath.with_suffix(f".bak.{timestamp}")
        filepath.rename(backup_path)
```

Example: `index.html` → `index.html.bak.20251030_143022`

## Logging System

### File Logging

All operations logged to `logs/agent.log`:

```python
logger.info("Creating plan for: {instruction}")
logger.info("Plan created: {json.dumps(plan)}")
logger.info("Generating content for: {filename}")
logger.info("Written: {filepath}")
logger.error("Generation failed: {e}")
```

### Result Logging

Last successful run saved to `last_run_result.json`:

```json
{
  "success": true,
  "project_name": "...",
  "files": [...],
  "plan": {...},
  "previews": {...},
  "timestamp": "..."
}
```

### Error Logging

Errors saved to `last_error.log`:

```
2025-10-30T14:30:22
Error: Failed to generate content
```

## Extending Functionality

### Adding New File Types

1. Update `_create_plan` to include new file type
2. Add generation logic in `_generate_file_content`
3. Update templates if needed

Example - adding `package.json`:

```python
def _create_plan(self, instruction: str, project_name: str) -> Dict:
    files_to_create = ["index.html", "style.css", "app.js", "README.md"]
    
    if "node" in instruction.lower() or "npm" in instruction.lower():
        files_to_create.append("package.json")
    
    # ...
```

### Adding Custom Prompts

Modify the `file_prompts` dictionary in `_generate_from_ai`:

```python
file_prompts = {
    "index.html": "Generate HTML...",
    "style.css": "Generate CSS...",
    "app.js": "Generate JavaScript...",
    "package.json": "Generate package.json with dependencies..."  # Add this
}
```

### Adding New Endpoints

In `backend/main.py`:

```python
@app.get("/templates")
async def list_templates():
    """List available templates"""
    return {
        "templates": ["calculator", "todo", "landing", "default"]
    }
```

## Testing

### Running Tests

```bash
# All tests
pytest tests/ -v

# Specific test
pytest tests/test_generate.py::test_health_endpoint -v

# With coverage
pytest tests/ --cov=backend --cov-report=html
```

### Writing New Tests

```python
def test_new_feature():
    """Test description"""
    response = client.post("/endpoint", json={...})
    assert response.status_code == 200
    data = response.json()
    assert data["expected_field"] == "expected_value"
```

## Environment Configuration

### Required

None - system works offline with templates

### Optional

- `GEMINI_API_KEY` - Enables AI generation

### Development

```bash
export GEMINI_API_KEY=your_key_here
uvicorn backend.main:app --reload --host 0.0.0.0 --port 5000
```

## Troubleshooting

### Issue: Gemini not available

**Solution**: Check API key is set and valid

```python
import os
print(os.getenv("GEMINI_API_KEY"))  # Should not be None
```

### Issue: Files not generated

**Solution**: Check logs

```bash
tail -f logs/agent.log
```

### Issue: Frontend can't reach API

**Solution**: Verify CORS is enabled in `backend/main.py`

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Performance Optimization

### Template Caching

Templates are loaded once at initialization:

```python
def __init__(self):
    self.templates = {  # Cached
        "calculator": self._get_calculator_template(),
        ...
    }
```

### Async Operations

FastAPI endpoints are async for better performance:

```python
@app.post("/generate")
async def generate_website(request: GenerateRequest):
    # Async handler
```

### File Writing

Files written with proper buffering:

```python
filepath.write_text(content)  # Efficient single write
```

## Security Considerations

### Input Validation

- Project names sanitized (spaces → hyphens, lowercase)
- Empty names rejected
- Instruction length can be limited

### File Safety

- Backups created before overwriting
- Files written to controlled directory (`generated/`)
- No arbitrary file paths allowed

### API Security

- CORS configured
- Request validation via Pydantic
- Error details sanitized in responses

## Future Enhancements

Potential improvements:

1. **Streaming Responses**: Real-time progress updates
2. **Project History**: Database of generated projects
3. **File Editing**: Modify generated files in UI
4. **Export**: Download projects as ZIP
5. **Conversation Mode**: Multi-turn refinement
6. **More Templates**: Additional starter templates
7. **Custom Themes**: User-selectable color schemes
8. **Code Validation**: Lint generated code
9. **Preview Server**: Serve generated sites dynamically
10. **Version Control**: Git integration for projects

## API Reference

See OpenAPI docs at `/docs` when server is running.

---

**Questions?** Check the main README or logs for more information.

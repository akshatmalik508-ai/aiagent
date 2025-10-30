import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from .llm import LLM, GeminiAdapter, TemplateAdapter


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WebsiteAgent:
    """Agent that generates complete website codebases"""
    
    def __init__(self, use_gemini: bool = True):
        self.use_gemini = use_gemini
        self.llm: LLM = self._initialize_llm()
        self.output_dir = Path("generated")
        self.logs_dir = Path("logs")
        
        # Create directories if they don't exist
        self.output_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        # Set up file logging
        log_file = self.logs_dir / "agent.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        logger.addHandler(file_handler)
    
    def _initialize_llm(self) -> LLM:
        """Initialize the appropriate LLM adapter"""
        if self.use_gemini:
            gemini = GeminiAdapter()
            if gemini.is_available():
                logger.info("Using GeminiAdapter")
                return gemini
            else:
                logger.warning("GeminiAdapter not available, falling back to TemplateAdapter")
                return TemplateAdapter()
        else:
            logger.info("Using TemplateAdapter")
            return TemplateAdapter()
    
    def _create_plan(self, instruction: str, project_name: str) -> Dict[str, Any]:
        """Create a plan for what files to generate"""
        logger.info(f"Creating plan for: {instruction}")
        
        # Determine file types based on instruction
        files_to_create = ["index.html", "style.css", "app.js", "README.md"]
        
        # Check if backend is needed
        if any(keyword in instruction.lower() for keyword in ["api", "backend", "server", "database"]):
            files_to_create.append("backend.py")
        
        plan = {
            "instruction": instruction,
            "project_name": project_name,
            "files": files_to_create,
            "timestamp": datetime.now().isoformat(),
            "llm_type": type(self.llm).__name__
        }
        
        logger.info(f"Plan created: {json.dumps(plan, indent=2)}")
        return plan
    
    def _generate_file_content(self, filename: str, instruction: str, project_name: str) -> str:
        """Generate content for a specific file"""
        logger.info(f"Generating content for: {filename}")
        
        if isinstance(self.llm, TemplateAdapter):
            # Use template-based generation
            return self._generate_from_template(filename, instruction, project_name)
        else:
            # Use AI-based generation
            return self._generate_from_ai(filename, instruction, project_name)
    
    def _generate_from_template(self, filename: str, instruction: str, project_name: str) -> str:
        """Generate file content using template adapter"""
        # Get the full template
        full_template = self.llm.generate(instruction)
        
        # Parse the template to extract specific file content
        content = self._parse_template_for_file(full_template, filename, project_name)
        return content
    
    def _parse_template_for_file(self, template: str, filename: str, project_name: str) -> str:
        """Parse template output to extract content for a specific file"""
        lines = template.split('\n')
        
        # Determine which section to extract based on filename
        if filename == "index.html":
            marker = "# HTML"
        elif filename == "style.css":
            marker = "# CSS"
        elif filename == "app.js":
            marker = "# JavaScript"
        elif filename == "README.md":
            return self._generate_readme(project_name)
        elif filename == "backend.py":
            return self._generate_backend_stub(project_name)
        else:
            return ""
        
        # Extract content between markers
        content_lines = []
        in_section = False
        
        for line in lines:
            if line.strip() == marker:
                in_section = True
                continue
            elif line.strip().startswith("# ") and in_section:
                break
            elif in_section:
                content_lines.append(line)
        
        return '\n'.join(content_lines).strip()
    
    def _generate_from_ai(self, filename: str, instruction: str, project_name: str) -> str:
        """Generate file content using AI"""
        if filename == "README.md":
            return self._generate_readme(project_name)
        elif filename == "backend.py":
            return self._generate_backend_stub(project_name)
        
        # Create a specific prompt for this file
        file_prompts = {
            "index.html": f"""Generate a complete, modern HTML file for a website based on this instruction: {instruction}

Requirements:
- Include proper DOCTYPE and meta tags
- Link to 'style.css' for styling
- Link to 'app.js' for JavaScript
- Use semantic HTML5 elements
- Make it responsive
- Include relevant content based on the instruction

Output only the HTML code, no explanations.""",
            
            "style.css": f"""Generate CSS styling for a website based on this instruction: {instruction}

Requirements:
- Modern, clean design
- Responsive layout
- Use flexbox or grid where appropriate
- Include hover effects and transitions
- Professional color scheme
- Mobile-first approach

Output only the CSS code, no explanations.""",
            
            "app.js": f"""Generate JavaScript code for a website based on this instruction: {instruction}

Requirements:
- Use vanilla JavaScript (no frameworks)
- Include necessary event listeners
- Implement core functionality
- Handle user interactions
- Use modern ES6+ syntax
- Include proper error handling

Output only the JavaScript code, no explanations."""
        }
        
        prompt = file_prompts.get(filename, f"Generate {filename} for: {instruction}")
        
        try:
            content = self.llm.generate(prompt)
            return content
        except Exception as e:
            logger.error(f"Error generating {filename}: {e}")
            return f"// Error generating {filename}: {e}"
    
    def _generate_readme(self, project_name: str) -> str:
        """Generate a README file"""
        return f"""# {project_name}

## Description
This project was generated by the py-agent-site-builder.

## Files
- `index.html` - Main HTML file
- `style.css` - Stylesheet
- `app.js` - JavaScript functionality

## How to Run
Simply open `index.html` in a web browser.

## Generated
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
    
    def _generate_backend_stub(self, project_name: str) -> str:
        """Generate a simple backend stub"""
        return f"""# Backend for {project_name}
# This is a simple FastAPI backend stub

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {{"message": "Welcome to {project_name} API"}}

@app.get("/health")
async def health():
    return {{"status": "ok"}}

# Add your custom endpoints here

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""
    
    def _backup_existing_file(self, filepath: Path):
        """Create a backup of an existing file"""
        if filepath.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = filepath.with_suffix(f".bak.{timestamp}")
            filepath.rename(backup_path)
            logger.info(f"Created backup: {backup_path}")
    
    def _write_files(self, project_path: Path, files_content: Dict[str, str]):
        """Write generated files to disk"""
        logger.info(f"Writing files to: {project_path}")
        
        for filename, content in files_content.items():
            filepath = project_path / filename
            
            # Backup existing file if it exists
            self._backup_existing_file(filepath)
            
            # Write new content
            filepath.write_text(content)
            logger.info(f"Written: {filepath}")
    
    def generate(self, instruction: str, project_name: str) -> Dict[str, Any]:
        """Main method to generate a complete website"""
        logger.info(f"Starting generation for project: {project_name}")
        logger.info(f"Instruction: {instruction}")
        
        try:
            # Step 1: Create plan
            plan = self._create_plan(instruction, project_name)
            
            # Step 2: Generate content for each file
            files_content = {}
            for filename in plan["files"]:
                content = self._generate_file_content(filename, instruction, project_name)
                files_content[filename] = content
            
            # Step 3: Write files to disk
            project_path = self.output_dir / project_name
            project_path.mkdir(exist_ok=True)
            self._write_files(project_path, files_content)
            
            # Step 4: Create file previews (first 500 chars of each file)
            previews = {
                filename: content[:500] + "..." if len(content) > 500 else content
                for filename, content in files_content.items()
            }
            
            # Step 5: Prepare result
            result = {
                "success": True,
                "project_name": project_name,
                "project_path": str(project_path),
                "files": list(files_content.keys()),
                "plan": plan,
                "previews": previews,
                "timestamp": datetime.now().isoformat()
            }
            
            # Step 6: Write result to JSON file
            result_file = Path("last_run_result.json")
            result_file.write_text(json.dumps(result, indent=2))
            
            logger.info("Generation completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Generation failed: {e}", exc_info=True)
            
            # Write error to file
            error_file = Path("last_error.log")
            error_file.write_text(f"{datetime.now().isoformat()}\n{str(e)}\n")
            
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

import pytest
import json
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "ok"
    assert "llm_available" in data
    assert "timestamp" in data


def test_generate_endpoint_calculator():
    """Test generating a calculator website"""
    request_data = {
        "instruction": "create a website for a calculator",
        "project_name": "test-calculator",
        "use_gemini": False  # Use template for deterministic testing
    }
    
    response = client.post("/generate", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert data["project_name"] == "test-calculator"
    assert "index.html" in data["files"]
    assert "app.js" in data["files"]
    assert "style.css" in data["files"]
    assert "README.md" in data["files"]
    
    # Verify files were actually created
    project_path = Path("generated/test-calculator")
    assert project_path.exists()
    assert (project_path / "index.html").exists()
    assert (project_path / "app.js").exists()


def test_generate_endpoint_todo():
    """Test generating a todo app"""
    request_data = {
        "instruction": "build a todo app",
        "project_name": "test-todo",
        "use_gemini": False
    }
    
    response = client.post("/generate", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["success"] is True
    assert len(data["files"]) >= 3  # At least HTML, CSS, JS


def test_generate_endpoint_invalid_project_name():
    """Test with invalid project name"""
    request_data = {
        "instruction": "create a website",
        "project_name": "",  # Empty project name
        "use_gemini": False
    }
    
    response = client.post("/generate", json=request_data)
    assert response.status_code == 400  # Bad request


def test_directory_traversal_prevention():
    """Test that directory traversal attempts are blocked"""
    malicious_names = [
        "../../../etc/passwd",
        "../../secret",
        "test/../../../etc",
        "test/../../bad",
        "..\\..\\windows",
        "test\\..\\bad",
        "../parent",
        "test/../bad",
        "bad/path",
        "bad\\path",
        "test@invalid",
        "test#invalid",
        "test$invalid"
    ]
    
    for malicious_name in malicious_names:
        request_data = {
            "instruction": "create a test website",
            "project_name": malicious_name,
            "use_gemini": False
        }
        
        response = client.post("/generate", json=request_data)
        assert response.status_code == 400, f"Failed to block malicious name: {malicious_name}"
        assert "Invalid project name" in response.json()["detail"]


def test_valid_project_names():
    """Test that valid project names are accepted"""
    valid_names = [
        "test-project",
        "my-app-123",
        "app1",
        "simple-todo",
        "calculator-v2"
    ]
    
    for valid_name in valid_names:
        request_data = {
            "instruction": "create a test website",
            "project_name": valid_name,
            "use_gemini": False
        }
        
        response = client.post("/generate", json=request_data)
        assert response.status_code == 200, f"Failed to accept valid name: {valid_name}"
        data = response.json()
        assert data["success"] is True


def test_list_projects():
    """Test listing generated projects"""
    response = client.get("/projects")
    assert response.status_code == 200
    
    data = response.json()
    assert "projects" in data
    assert isinstance(data["projects"], list)


def test_last_run_result_created():
    """Test that last_run_result.json is created"""
    # Generate a project first
    request_data = {
        "instruction": "simple website",
        "project_name": "test-simple",
        "use_gemini": False
    }
    
    client.post("/generate", json=request_data)
    
    # Check if result file exists
    result_file = Path("last_run_result.json")
    assert result_file.exists()
    
    # Verify it's valid JSON
    with open(result_file) as f:
        data = json.load(f)
        assert "success" in data
        assert data["success"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

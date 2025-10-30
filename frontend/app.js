// API Configuration
const API_BASE_URL = window.location.origin;

// DOM Elements
const instructionInput = document.getElementById('instruction');
const projectNameInput = document.getElementById('projectName');
const useGeminiCheckbox = document.getElementById('useGemini');
const generateBtn = document.getElementById('generateBtn');
const btnText = generateBtn.querySelector('.btn-text');
const loader = generateBtn.querySelector('.loader');

const statusSection = document.getElementById('statusSection');
const statusBadge = document.getElementById('statusBadge');
const statusMessage = document.getElementById('statusMessage');

const resultsSection = document.getElementById('resultsSection');
const resultProjectName = document.getElementById('resultProjectName');
const resultPath = document.getElementById('resultPath');
const resultFiles = document.getElementById('resultFiles');
const previewFrame = document.getElementById('previewFrame');
const filesContent = document.getElementById('filesContent');
const planContent = document.getElementById('planContent');

// Tab Management
const tabButtons = document.querySelectorAll('.tab-button');
const tabPanes = document.querySelectorAll('.tab-pane');

tabButtons.forEach(button => {
    button.addEventListener('click', () => {
        const tabName = button.dataset.tab;
        
        // Remove active class from all buttons and panes
        tabButtons.forEach(btn => btn.classList.remove('active'));
        tabPanes.forEach(pane => pane.classList.remove('active'));
        
        // Add active class to clicked button and corresponding pane
        button.classList.add('active');
        document.getElementById(`${tabName}Tab`).classList.add('active');
    });
});

// Auto-generate project name from instruction
instructionInput.addEventListener('input', () => {
    if (!projectNameInput.value || projectNameInput.value === projectNameInput.dataset.auto) {
        const instruction = instructionInput.value.toLowerCase();
        let projectName = 'my-website';
        
        // Extract potential project name from instruction
        if (instruction.includes('calculator')) {
            projectName = 'calculator-app';
        } else if (instruction.includes('todo')) {
            projectName = 'todo-app';
        } else if (instruction.includes('bakery')) {
            projectName = 'bakery-site';
        } else if (instruction.includes('landing')) {
            projectName = 'landing-page';
        } else if (instruction.includes('blog')) {
            projectName = 'blog-site';
        } else if (instruction.includes('portfolio')) {
            projectName = 'portfolio';
        } else if (instruction.includes('quiz')) {
            projectName = 'quiz-app';
        } else {
            // Use first few words
            const words = instruction.split(' ').filter(w => w.length > 2).slice(0, 2);
            if (words.length > 0) {
                projectName = words.join('-').replace(/[^a-z0-9-]/g, '');
            }
        }
        
        projectNameInput.value = projectName;
        projectNameInput.dataset.auto = projectName;
    }
});

// Generate Website
generateBtn.addEventListener('click', async () => {
    const instruction = instructionInput.value.trim();
    const projectName = projectNameInput.value.trim();
    const useGemini = useGeminiCheckbox.checked;
    
    // Validation
    if (!instruction) {
        alert('Please enter an instruction for what website you want to create.');
        instructionInput.focus();
        return;
    }
    
    if (!projectName) {
        alert('Please enter a project name.');
        projectNameInput.focus();
        return;
    }
    
    // Show loading state
    setLoading(true);
    showStatus('processing', 'Generating your website...');
    resultsSection.style.display = 'none';
    
    try {
        // Call the API
        const response = await fetch(`${API_BASE_URL}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                instruction,
                project_name: projectName,
                use_gemini: useGemini
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.error || 'Generation failed');
        }
        
        if (data.success) {
            showStatus('success', 'Website generated successfully!');
            displayResults(data);
        } else {
            throw new Error(data.error || 'Generation failed');
        }
        
    } catch (error) {
        console.error('Generation error:', error);
        showStatus('error', `Error: ${error.message}`);
    } finally {
        setLoading(false);
    }
});

// UI Helper Functions
function setLoading(isLoading) {
    generateBtn.disabled = isLoading;
    btnText.style.display = isLoading ? 'none' : 'inline';
    loader.style.display = isLoading ? 'inline-block' : 'none';
}

function showStatus(type, message) {
    statusSection.style.display = 'block';
    statusBadge.className = `status-badge ${type}`;
    statusBadge.textContent = type === 'processing' ? 'Processing...' : 
                              type === 'success' ? 'Success' : 'Error';
    statusMessage.textContent = message;
}

function displayResults(data) {
    // Show results section
    resultsSection.style.display = 'block';
    
    // Display basic info
    resultProjectName.textContent = data.project_name;
    resultPath.textContent = data.project_path;
    resultFiles.textContent = data.files.join(', ');
    
    // Display file previews
    displayFilePreviews(data.previews);
    
    // Display plan
    planContent.textContent = JSON.stringify(data.plan, null, 2);
    
    // Display preview iframe
    displayPreview(data);
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function displayFilePreviews(previews) {
    filesContent.innerHTML = '';
    
    for (const [filename, content] of Object.entries(previews)) {
        const fileDiv = document.createElement('div');
        fileDiv.className = 'file-preview';
        
        fileDiv.innerHTML = `
            <div class="file-header">${filename}</div>
            <div class="file-content">
                <pre>${escapeHtml(content)}</pre>
            </div>
        `;
        
        filesContent.appendChild(fileDiv);
    }
}

function displayPreview(data) {
    // Check if index.html exists in previews
    if (data.previews && data.previews['index.html']) {
        // Get all file contents
        const files = data.previews;
        
        // Create a complete HTML document with inline CSS and JS
        let htmlContent = files['index.html'];
        
        // Inject CSS if available
        if (files['style.css']) {
            htmlContent = htmlContent.replace(
                '<link rel="stylesheet" href="style.css">',
                `<style>${files['style.css']}</style>`
            );
        }
        
        // Inject JS if available
        if (files['app.js']) {
            htmlContent = htmlContent.replace(
                '<script src="app.js"></script>',
                `<script>${files['app.js']}</script>`
            );
        }
        
        // Set iframe content
        const blob = new Blob([htmlContent], { type: 'text/html' });
        const url = URL.createObjectURL(blob);
        previewFrame.src = url;
    } else {
        previewFrame.srcdoc = '<p style="padding: 2rem; text-align: center;">No preview available</p>';
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Check API health on load
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        console.log('API Health:', data);
        
        // Update UI to show Gemini availability
        if (!data.llm_available.gemini) {
            useGeminiCheckbox.checked = false;
            console.warn('Gemini not available, using template fallback');
        }
    } catch (error) {
        console.error('Health check failed:', error);
    }
}

// Initialize
checkHealth();

// Allow Enter key in project name field
projectNameInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        generateBtn.click();
    }
});

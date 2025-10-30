import os
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class LLM(ABC):
    """Base abstract class for LLM adapters"""
    
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate content from a prompt"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the LLM is available"""
        pass


class GeminiAdapter(LLM):
    """Adapter for Google Gemini API"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self._client = None
        
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._client = genai.GenerativeModel('gemini-1.5-flash')
            except ImportError:
                print("Warning: google-generativeai not installed. Using template fallback.")
            except Exception as e:
                print(f"Warning: Could not initialize Gemini: {e}")
    
    def is_available(self) -> bool:
        """Check if Gemini is available"""
        return self._client is not None
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate content using Gemini API"""
        if not self.is_available():
            raise RuntimeError("Gemini adapter is not available")
        
        try:
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            response = self._client.generate_content(full_prompt)
            return response.text
        except Exception as e:
            raise RuntimeError(f"Gemini generation failed: {e}")


class TemplateAdapter(LLM):
    """Offline fallback adapter that uses deterministic templates"""
    
    def __init__(self):
        self.templates = {
            "calculator": self._get_calculator_template(),
            "todo": self._get_todo_template(),
            "landing": self._get_landing_template(),
            "default": self._get_default_template()
        }
    
    def is_available(self) -> bool:
        """Template adapter is always available"""
        return True
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate content using templates"""
        prompt_lower = prompt.lower()
        
        # Determine which template to use based on keywords
        if "calculator" in prompt_lower or "calc" in prompt_lower:
            template_key = "calculator"
        elif "todo" in prompt_lower or "task" in prompt_lower:
            template_key = "todo"
        elif "landing" in prompt_lower or "homepage" in prompt_lower or "bakery" in prompt_lower:
            template_key = "landing"
        else:
            template_key = "default"
        
        return self.templates[template_key]
    
    def _get_calculator_template(self) -> str:
        return """
# HTML
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Calculator</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="calculator">
        <h1>Calculator</h1>
        <input type="text" id="display" readonly>
        <div class="buttons">
            <button onclick="appendNumber('7')">7</button>
            <button onclick="appendNumber('8')">8</button>
            <button onclick="appendNumber('9')">9</button>
            <button onclick="setOperation('/')">/</button>
            <button onclick="appendNumber('4')">4</button>
            <button onclick="appendNumber('5')">5</button>
            <button onclick="appendNumber('6')">6</button>
            <button onclick="setOperation('*')">*</button>
            <button onclick="appendNumber('1')">1</button>
            <button onclick="appendNumber('2')">2</button>
            <button onclick="appendNumber('3')">3</button>
            <button onclick="setOperation('-')">-</button>
            <button onclick="appendNumber('0')">0</button>
            <button onclick="clearDisplay()">C</button>
            <button onclick="calculate()">=</button>
            <button onclick="setOperation('+')">+</button>
        </div>
    </div>
    <script src="app.js"></script>
</body>
</html>

# CSS
body {
    font-family: Arial, sans-serif;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.calculator {
    background: white;
    padding: 2rem;
    border-radius: 10px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
}

h1 {
    text-align: center;
    color: #333;
    margin-top: 0;
}

#display {
    width: 100%;
    padding: 1rem;
    font-size: 1.5rem;
    border: 2px solid #667eea;
    border-radius: 5px;
    margin-bottom: 1rem;
    text-align: right;
}

.buttons {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.5rem;
}

button {
    padding: 1rem;
    font-size: 1.2rem;
    border: none;
    background: #667eea;
    color: white;
    border-radius: 5px;
    cursor: pointer;
    transition: background 0.3s;
}

button:hover {
    background: #764ba2;
}

# JavaScript
let display = document.getElementById('display');
let currentValue = '';
let previousValue = '';
let operation = null;

function appendNumber(number) {
    currentValue += number;
    display.value = currentValue;
}

function setOperation(op) {
    if (currentValue === '') return;
    if (previousValue !== '') {
        calculate();
    }
    operation = op;
    previousValue = currentValue;
    currentValue = '';
}

function calculate() {
    let result;
    const prev = parseFloat(previousValue);
    const current = parseFloat(currentValue);
    
    if (isNaN(prev) || isNaN(current)) return;
    
    switch (operation) {
        case '+':
            result = prev + current;
            break;
        case '-':
            result = prev - current;
            break;
        case '*':
            result = prev * current;
            break;
        case '/':
            result = prev / current;
            break;
        default:
            return;
    }
    
    currentValue = result.toString();
    operation = null;
    previousValue = '';
    display.value = currentValue;
}

function clearDisplay() {
    currentValue = '';
    previousValue = '';
    operation = null;
    display.value = '';
}
"""
    
    def _get_todo_template(self) -> str:
        return """
# HTML
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Todo App</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="todo-container">
        <h1>My Todo List</h1>
        <div class="input-section">
            <input type="text" id="todoInput" placeholder="Add a new task...">
            <button onclick="addTodo()">Add</button>
        </div>
        <ul id="todoList"></ul>
    </div>
    <script src="app.js"></script>
</body>
</html>

# CSS
body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
}

.todo-container {
    background: white;
    padding: 2rem;
    border-radius: 10px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    width: 400px;
    max-width: 90%;
}

h1 {
    text-align: center;
    color: #333;
    margin-top: 0;
}

.input-section {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 1rem;
}

#todoInput {
    flex: 1;
    padding: 0.75rem;
    border: 2px solid #1e3c72;
    border-radius: 5px;
    font-size: 1rem;
}

button {
    padding: 0.75rem 1.5rem;
    background: #1e3c72;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 1rem;
}

button:hover {
    background: #2a5298;
}

#todoList {
    list-style: none;
    padding: 0;
}

.todo-item {
    display: flex;
    align-items: center;
    padding: 0.75rem;
    background: #f5f5f5;
    margin-bottom: 0.5rem;
    border-radius: 5px;
}

.todo-item.completed {
    text-decoration: line-through;
    opacity: 0.6;
}

.todo-item input[type="checkbox"] {
    margin-right: 0.75rem;
}

.todo-item button {
    margin-left: auto;
    padding: 0.25rem 0.75rem;
    background: #dc3545;
    font-size: 0.875rem;
}

.todo-item button:hover {
    background: #c82333;
}

# JavaScript
let todos = [];

function addTodo() {
    const input = document.getElementById('todoInput');
    const text = input.value.trim();
    
    if (text === '') return;
    
    todos.push({
        id: Date.now(),
        text: text,
        completed: false
    });
    
    input.value = '';
    renderTodos();
}

function toggleTodo(id) {
    todos = todos.map(todo => 
        todo.id === id ? { ...todo, completed: !todo.completed } : todo
    );
    renderTodos();
}

function deleteTodo(id) {
    todos = todos.filter(todo => todo.id !== id);
    renderTodos();
}

function renderTodos() {
    const list = document.getElementById('todoList');
    list.innerHTML = '';
    
    todos.forEach(todo => {
        const li = document.createElement('li');
        li.className = 'todo-item' + (todo.completed ? ' completed' : '');
        li.innerHTML = `
            <input type="checkbox" ${todo.completed ? 'checked' : ''} 
                   onchange="toggleTodo(${todo.id})">
            <span>${todo.text}</span>
            <button onclick="deleteTodo(${todo.id})">Delete</button>
        `;
        list.appendChild(li);
    });
}

document.getElementById('todoInput').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') addTodo();
});
"""
    
    def _get_landing_template(self) -> str:
        return """
# HTML
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <nav>
            <div class="logo">YourBrand</div>
            <ul>
                <li><a href="#home">Home</a></li>
                <li><a href="#about">About</a></li>
                <li><a href="#services">Services</a></li>
                <li><a href="#contact">Contact</a></li>
            </ul>
        </nav>
    </header>
    
    <section class="hero">
        <div class="hero-content">
            <h1>Welcome to Our Amazing Service</h1>
            <p>We provide the best solutions for your needs</p>
            <button onclick="scrollToContact()">Get Started</button>
        </div>
    </section>
    
    <section id="about" class="section">
        <h2>About Us</h2>
        <p>We are dedicated to providing excellent service and quality products.</p>
    </section>
    
    <section id="services" class="section">
        <h2>Our Services</h2>
        <div class="services-grid">
            <div class="service-card">
                <h3>Service 1</h3>
                <p>Description of service 1</p>
            </div>
            <div class="service-card">
                <h3>Service 2</h3>
                <p>Description of service 2</p>
            </div>
            <div class="service-card">
                <h3>Service 3</h3>
                <p>Description of service 3</p>
            </div>
        </div>
    </section>
    
    <section id="contact" class="section">
        <h2>Contact Us</h2>
        <form id="contactForm">
            <input type="text" placeholder="Name" required>
            <input type="email" placeholder="Email" required>
            <textarea placeholder="Message" required></textarea>
            <button type="submit">Send Message</button>
        </form>
    </section>
    
    <footer>
        <p>&copy; 2025 YourBrand. All rights reserved.</p>
    </footer>
    
    <script src="app.js"></script>
</body>
</html>

# CSS
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Arial', sans-serif;
    line-height: 1.6;
}

header {
    background: #333;
    color: white;
    padding: 1rem 0;
    position: fixed;
    width: 100%;
    top: 0;
    z-index: 1000;
}

nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 2rem;
}

.logo {
    font-size: 1.5rem;
    font-weight: bold;
}

nav ul {
    display: flex;
    list-style: none;
    gap: 2rem;
}

nav a {
    color: white;
    text-decoration: none;
}

.hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 150px 2rem 100px;
    text-align: center;
    margin-top: 60px;
}

.hero-content h1 {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.hero button {
    padding: 1rem 2rem;
    font-size: 1.1rem;
    background: white;
    color: #667eea;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    margin-top: 2rem;
}

.section {
    padding: 4rem 2rem;
    max-width: 1200px;
    margin: 0 auto;
}

.section h2 {
    text-align: center;
    font-size: 2.5rem;
    margin-bottom: 2rem;
}

.services-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 2rem;
    margin-top: 2rem;
}

.service-card {
    padding: 2rem;
    background: #f5f5f5;
    border-radius: 10px;
    text-align: center;
}

form {
    max-width: 600px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

input, textarea {
    padding: 1rem;
    border: 2px solid #ddd;
    border-radius: 5px;
    font-size: 1rem;
}

textarea {
    min-height: 150px;
    resize: vertical;
}

form button {
    padding: 1rem;
    background: #667eea;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 1.1rem;
}

footer {
    background: #333;
    color: white;
    text-align: center;
    padding: 2rem;
}

# JavaScript
function scrollToContact() {
    document.getElementById('contact').scrollIntoView({ behavior: 'smooth' });
}

document.getElementById('contactForm').addEventListener('submit', function(e) {
    e.preventDefault();
    alert('Thank you for your message! We will get back to you soon.');
    this.reset();
});

document.querySelectorAll('nav a').forEach(link => {
    link.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});
"""
    
    def _get_default_template(self) -> str:
        return """
# HTML
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Website</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>Welcome to My Website</h1>
        <p>This is a simple website generated by the agentic site builder.</p>
        <button onclick="handleClick()">Click Me</button>
        <div id="output"></div>
    </div>
    <script src="app.js"></script>
</body>
</html>

# CSS
body {
    font-family: 'Arial', sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
}

.container {
    background: white;
    padding: 3rem;
    border-radius: 10px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    text-align: center;
    max-width: 600px;
}

h1 {
    color: #333;
    margin-bottom: 1rem;
}

p {
    color: #666;
    margin-bottom: 2rem;
}

button {
    padding: 1rem 2rem;
    background: #667eea;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 1rem;
}

button:hover {
    background: #764ba2;
}

#output {
    margin-top: 2rem;
    padding: 1rem;
    background: #f5f5f5;
    border-radius: 5px;
    min-height: 50px;
}

# JavaScript
function handleClick() {
    const output = document.getElementById('output');
    output.innerHTML = `<p>Button clicked at ${new Date().toLocaleTimeString()}</p>`;
}
"""

# Recipe Recommendation Chatbot (Offline)

A complete local-first recipe recommendation chatbot powered by Ollama. All processing happens offline on your machine—no internet required after setup.

**[Table of Contents](#-table-of-contents)** | **[Full Process Flow](#-complete-process-flow)** | **[Architecture](#-system-architecture)** | **[Quick Start](#-quick-start)**

---

## 📑 Table of Contents

1. [Overview & Features](#-overview--features)
2. [System Architecture](#-system-architecture)
3. [Complete Process Flow](#-complete-process-flow)
4. [Quick Start Guide](#-quick-start-guide)
5. [Detailed Setup](#-detailed-setup)
6. [How It Works: Technical Deep Dive](#-how-it-works-technical-deep-dive)
7. [API Reference](#-api-reference)
8. [Guardrails System](#-guardrails-system)
9. [Troubleshooting](#-troubleshooting)

---

## 🎯 Overview & Features

### What This Project Does

A intelligent recipe assistant that:
- Suggests recipes based on your available ingredients
- Respects dietary preferences (vegan, vegetarian, gluten-free, nut-free, dairy-free)
- Blocks dangerous/spoiled ingredients for safety
- Answers cooking questions in natural language
- Runs 100% locally on your machine

### Key Features

| Feature | Description |
|---------|-------------|
| **Offline Operation** | All processing uses local Ollama models—no cloud services |
| **Smart Ingredient Matching** | Suggests recipes ranked by ingredient compatibility |
| **Safety Guardrails** | Blocks dangerous ingredients (spoiled, poison, unsafe) |
| **Dietary Compatibility** | Prevents conflicts (e.g., chicken + vegetarian filter) |
| **Chat Interface** | Ask questions like "How do I make pan-fried chicken?" |
| **No Dependencies** | No external APIs, no account required |
| **Beautiful UI** | Responsive web interface (works on desktop & mobile) |

### Technology Stack

- **Backend**: Python 3.8+ with Flask REST API
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **AI Engine**: Ollama (local inference)
- **Language Model**: Mistral 7B (or alternatives)
- **No external APIs or cloud services**

---

## 🏛️ System Architecture

### Complete System Diagram

```
┌──────────────────────────────────────────────────────────────┐
│              🖥️  USER'S COMPUTER (Fully Offline)             │
├──────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌─────────────────┐              ┌────────────────────┐      │
│  │  🌐 FRONTEND    │◄────HTTP────►│  🐍 BACKEND        │      │
│  │  10.0 or File  │      ↕        │  (Flask REST API)  │      │
│  │                 │   (JSON)      │                    │      │
│  │ • Ingredient UI │              │ • Routing          │      │
│  │ • Filter Tags   │              │ • State Management │      │
│  │ • Recipe List   │              │ • Guardrails       │      │
│  │ • Chat Box      │              │ • Orchestration    │      │
│  └────────┬────────┘              └────────┬───────────┘      │
│           │                                 │                  │
│           │ (JavaScript Fetch API)          │                  │
│           └─────────────────┬───────────────┘                  │
│                             │                                  │
│                             ▼                                  │
│                    ┌────────────────┐                          │
│                    │  🔐 GUARDRAILS │                          │
│                    │   System       │                          │
│                    │                │                          │
│                    │ ✓ SafetyCheck  │                          │
│                    │ ✓ DietaryCheck │                          │
│                    │ ✓ ChatCheck    │                          │
│                    └────────┬───────┘                          │
│                             │                                  │
│                             ▼                                  │
│                    ┌────────────────────┐                      │
│                    │  🤖 OLLAMA ENGINE  │                      │
│                    │  (Port 11434)      │                      │
│                    │                    │                      │
│                    │  • Connection Mgmt │                      │
│                    │  • Model Loading   │                      │
│                    │  • Inference API   │                      │
│                    └────────┬───────────┘                      │
│                             │                                  │
│                             ▼                                  │
│                 ┌──────────────────────┐                       │
│                 │  💡 LLM MODEL (7B)   │                       │
│                 │  • Mistral (7B)      │                       │
│                 │  • In RAM/GPU Memory │                       │
│                 │  • 5-7GB storage     │                       │
│                 │  • Generates: recipes,│                      │
│                 │    answers, suggestions│                     │
│                 └──────────────────────┘                       │
│                                                                │
└──────────────────────────────────────────────────────────────┘

Data Flow: All requests loop through Guardrails before Ollama
No external network calls. 100% offline processing.
```

### Component Responsibilities

| Component | Role | Technology |
|-----------|------|-----------|
| **Frontend** (index.html) | User interface | HTML/CSS/JS |
| **Backend API** (app.py) | Route handling & orchestration | Flask |
| **Guardrails** (guardrails.py) | Safety & validation checks | Python |
| **Ollama Service** (ollama_service.py) | LLM integration | HTTP client |
| **Ollama Engine** | Local model inference | Ollama binary |

---

## 🔄 Complete Process Flow

### User Journey: From Ingredients to Recipes

```
┌─────────────────────────────────────────────────────────────────━┐
│                    🌀 END-TO-END PROCESS FLOW                    │
└─────────────────────────────────────────────────────────────────━┘

STEP 1️⃣  USER ADDS INGREDIENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  User: "I have rice, chicken, tomato"
  Action: Type in ingredient box → Click "Add"
  
  ↓ Frontend sends POST /api/ingredients
  
  Payload:
  {
    "ingredients": ["rice", "chicken", "tomato"],
    "dietary_filters": [""]
  }


STEP 2️⃣  BACKEND RECEIVES REQUEST (app.py)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Handler: POST /api/ingredients endpoint
  
  ↓ Extract data from JSON request


STEP 3️⃣  SAFETY CHECK (Guardrails)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Question: Are any ingredients dangerous?
  
  SafetyGuardrails.check_ingredient_safety(ingredients)
  
  Checks: spoiled food, poison, rotten, dangerous items
  
  ├─ ✅ SAFE: Continue to next step
  └─ ⛔ UNSAFE: 
       → Return error with status='danger'
       → Frontend shows red alert with warnings
       → NO recipes generated
       → Process STOPS


STEP 4️⃣  ADD TO USER SESSION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Store in memory:
  - user_ingredients = {'rice', 'chicken', 'tomato'}
  - user_dietary_filters = set()  [empty if user didn't select any]


STEP 5️⃣  DIETARY COMPATIBILITY CHECK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Question: Do ingredients match dietary filters?
  
  DietaryGuardrails.check_dietary_compatibility(ingredients, filters)
  
  Example conflicts:
  ├─ Chicken + Vegetarian filter = ⚠️ CONFLICT
  ├─ Milk + Vegan filter = ⚠️ CONFLICT
  └─ Rice + Gluten-free = ✅ OK
  
  ├─ ✅ COMPATIBLE: Continue
  └─ ⚠️ CONFLICT: 
       → Return warning with status='warning'
       → Show conflict list to user
       → Still generate recipes but highlight warning
       → User can review or correct ingredients


STEP 6️⃣  RECIPE SUGGESTION (Ollama AI)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Call: ollama.suggest_recipe_names(ingredients, filters)
  
  Ollama Prompt:
  "Given these ingredients: rice, chicken, tomato
   Suggest 5 recipe names that use most of these.
   Format as JSON with name, time, difficulty, dietary tags."
  
  Ollama Process:
  ├─ Load Mistral 7B model into RAM
  ├─ Process prompt through neural network
  ├─ Generate recipe suggestions token-by-token
  └─ Parse JSON response
  
  Response (1-5 seconds):
  {
    "recipes": [
      {
        "name": "Chicken Fried Rice",
        "time": "30 min",
        "difficulty": "Easy",
        "dietary": "non-veg"
      },
      {
        "name": "Tomato Rice Pilaf",
        "time": "40 min",
        "difficulty": "Medium",
        "dietary": "vegetarian"
      },
      ...
    ]
  }


STEP 7️⃣  TRANSFORM & RETURN TO FRONTEND
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Backend transforms recipe format and sends back:
  
  {
    "status": "success",
    "message": "Found 5 recipes in 3.2s",
    "recipes": [
      {
        "name": "Chicken Fried Rice",
        "time_mins": 30,
        "difficulty": "Easy",
        "vegetarian": false
      },
      ...
    ],
    "suggestion_time": 3.2
  }


STEP 8️⃣  FRONTEND DISPLAYS RECIPES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  User sees list in left panel:
  
  ┌─────────────────────────┐
  │ 🍳 Recipes (5 found)     │
  ├─────────────────────────┤
  │ Chicken Fried Rice      │
  │ ⏱️  30 min | Easy        │
  │                         │
  │ Tomato Rice Pilaf       │
  │ ⏱️  40 min | Medium      │
  │                         │
  │ ... [more recipes]      │
  └─────────────────────────┘


STEP 9️⃣  USER CLICKS RECIPE FOR DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  User clicks "Chicken Fried Rice"
  
  Action: Chat message "Tell me more about Chicken Fried Rice"
  
  ↓ POST /api/chat request


STEP 🔟 CHAT GUARDRAILS
━━━━━━━━━━━━━━━━━━━━━━
  Two checks:
  
  1️⃣  Recipe Safety Check
      SafetyGuardrails.check_recipe_safety(message)
      → Blocks attempts to cook with dangerous ingredients
      → Blocks "how to use spoiled food" etc.
  
  2️⃣  Recipe-Related Check
      ChatbotGuardrails.is_recipe_related(message)
      → Ensures question is about cooking/recipes
      → Rejects: "What's the weather?" or random questions


STEP 1️⃣1️⃣ OLLAMA GENERATES DETAILED RESPONSE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Prompt to Ollama:
  "User asked: 'Tell me more about Chicken Fried Rice'
   User has: rice, chicken, tomato
   Provide: full recipe with ingredients, method, tips"
  
  Ollama generates 2-5 second response with:
  - Full ingredient list
  - Step-by-step instructions
  - Cooking tips
  - Variations
  - Substitutions for unavailable items


STEP 1️⃣2️⃣ BACKEND RETURNS CHAT RESPONSE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Response sent to frontend:
  
  {
    "status": "success",
    "message": "Chicken Fried Rice! Here's how to make...",
    "response_time": 4.5
  }


STEP 1️⃣3️⃣ FRONTEND SHOWS ANSWER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Chat window displays:
  
  👤 You: Tell me more about Chicken Fried Rice
  
  🤖 Assistant:
     Chicken Fried Rice is a quick, popular dish...
     
     Ingredients needed:
     • Rice (2 cups, cooked & cooled)
     • Chicken (200g, diced)
     • Tomato (1 medium)
     ...
     
     Instructions:
     1. Heat oil in wok...
     2. Add chicken, cook until...
     ...
```

---

## 🚀 Quick Start Guide

### 1. **Check Prerequisites**

```bash
# Check Python version
python --version  # Should be 3.8+

# Check if Ollama is installed
ollama --version
```

### 2. **Install Ollama** (5 minutes)

- Download from [ollama.ai](https://ollama.ai)
- Install and follow setup prompts
- In a terminal, run: `ollama serve`
- Keep this terminal open

### 3. **Download a Language Model** (10-30 minutes)

```bash
# Recommended model (good balance)
ollama pull mistral

# OR lightweight alternative
ollama pull neural-chat

# OR ultra-lightweight (minimal resources)
ollama pull tinyllama
```

### 4. **Install Python Dependencies**

```bash
cd recipe-chatbot
pip install -r requirements.txt
```

### 5. **Start Backend Server**

```bash
python backend/app.py
```

You should see:
```
🍳 Recipe Recommendation Chatbot Backend
Starting Flask server...
Server running at http://localhost:5000
```

### 6. **Open Frontend**

**Option A: Direct File**
```
file:///C:/path/to/recipe-chatbot/frontend/index.html
```

**Option B: Local Web Server**
```bash
cd frontend
python -m http.server 8000
# Then visit http://localhost:8000
```

### 7. **Start Using!**

1. Type an ingredient: "chicken"
2. Click "Add Ingredient"
3. Click "Find Recipes"
4. See suggestions appear
5. Click a recipe name to ask for details
6. Chat for cooking help!

---

## 🛠️ Detailed Setup

### Requirements

- **OS**: Windows 10+, macOS 10.12+, or Linux
- **RAM**: 4GB minimum (8GB+ recommended for better performance)
- **Disk**: 10GB free (for models)
- **Browser**: Chrome, Firefox, Edge, Safari (any modern browser)

### Step-by-Step Installation

#### A. Install Ollama

**Windows:**
- Download from https://ollama.ai/download/windows
- Run installer, follow prompts
- Verify: `ollama --version`

**macOS:**
- Download from https://ollama.ai/download/mac
- Install, verify with `ollama --version`

**Linux:**
```bash
curl https://ollama.ai/install.sh | sh
ollama --version
```

#### B. Start Ollama Server

```bash
ollama serve
```

Keep this terminal open always. You should see:
```
listening on 127.0.0.1:11434
```

#### C. Download Model (in another terminal)

```bash
# Recommended
ollama pull mistral

# Lightweight
ollama pull neural-chat

# Ultra-lightweight
ollama pull tinyllama
```

First download takes time (5-7 GB). Subsequent loads are much faster.

#### D. Install Python & Dependencies

```bash
# Verify Python
python --version  # Should output 3.8+

# Navigate to project
cd recipe-chatbot

# Install dependencies
pip install -r requirements.txt
```

#### E. Start Backend

```bash
python backend/app.py
```

Look for:
```
🍳 Recipe Recommendation Chatbot Backend
Starting Flask server...
Server running at http://localhost:5000
```

#### F. Open Frontend

Open browser to:
```
http://localhost:8000
```

Or direct file path:
```
file:///C:/full/path/to/recipe-chatbot/frontend/index.html
```

---

## 🔧 How It Works: Technical Deep Dive

### Data Flow Architecture

```
User Input
    ↓
Frontend (JavaScript) 
    ↓ [JSON HTTP POST]
Backend Flask Server (Python)
    ├→ Parse & validate request
    ├→ Run safety checks (guardrails)
    ├→ Store user session
    ├→ Call Ollama service
    ├→ Get AI response
    ├→ Format response
    ↓
Return JSON response
    ↓
Frontend displays results
    ↓
User sees recipes/answers
```

### Three Core Services

#### 1. **SafetyGuardrails** (`guardrails.py`)
- **Purpose**: Blocks dangerous ingredients
- **Data**: Spoiled, poison, rotten items list
- **Check**: ingredient safety, recipe safety
- **Action**: Returns danger status → No recipes generated

#### 2. **DietaryGuardrails** (`guardrails.py`)
- **Purpose**: Prevents dietary conflicts
- **Data**: Maps filters to incompatible ingredients
- **Check**: Vegetarian + chicken = CONFLICT
- **Action**: Returns warning status → Still shows recipes

#### 3. **ChatbotGuardrails** (`guardrails.py`)
- **Purpose**: Ensures recipe-related questions only
- **Check**: Is question about cooking/recipes?
- **Action**: Only food questions allowed → Blocks random topics

### Ollama Integration Flow

```python
# 1. Initialize Ollama connection
ollama = OllamaService(base_url="http://localhost:11434", model="mistral")

# 2. Check connection
status = ollama.check_connection()
# Returns: {connected: True/False, models: [...], message: "..."}

# 3. Generate recipes
result = ollama.suggest_recipe_names(
    ingredients=["rice", "chicken"],
    dietary_filters=["vegetarian"]
)

# 4. Ollama calls Mistral model at http://localhost:11434/api/generate
# 5. Model processes prompt → generates recipes → returns JSON
# 6. Parse and return to frontend

# 7. For chat, call generate again with user message
chat_result = ollama.generate_response(
    message="Tell me about this recipe",
    ingredients=user_ingredients,
    filters=user_dietary_filters
)
```

### Session State Management

The backend stores user session in memory:

```python
# While server runs, these persist:
user_ingredients = {'rice', 'chicken', 'tomato'}  # Set for fast lookup
user_dietary_filters = {'vegetarian'}  # Current active filters
conversation_history = [...]  # Chat history for context
```

Session clears when server restarts.

---

## 📡 API Reference

### REST Endpoints

#### 1. **GET /api/status**
```
Purpose: Check system health
Response:
{
  "status": "ok",
  "ollama_connected": true,
  "ollama_models": ["mistral", "neural-chat"],
  "ingredients_stored": 3,
  "dietary_filters": ["vegetarian"],
  "message": "Ollama connected"
}
```

#### 2. **POST /api/ingredients**
```
Purpose: Add ingredients and get recipe suggestions
Request:
{
  "ingredients": ["rice", "chicken"],
  "dietary_filters": ["vegetarian"]
}

Responses:

SUCCESS (status: "success"):
{
  "status": "success",
  "message": "Found 5 recipes",
  "recipes": [
    {
      "name": "Chicken Biryani",
      "time_mins": 45,
      "difficulty": "Medium",
      "vegetarian": false
    }
  ],
  "suggestion_time": 3.2
}

DANGER (status: "danger"):
{
  "status": "danger",
  "message": "⚠️ Spoiled food detected",
  "unsafe_items": ["spoiled milk"],
  "recipes": []
}

WARNING (status: "warning"):
{
  "status": "warning",
  "message": "⚠️ Dietary conflict detected",
  "conflicts": ["chicken conflicts with vegetarian"],
  "recipes": []
}
```

#### 3. **POST /api/chat**
```
Purpose: Chat about recipes
Request:
{
  "message": "How do I make this recipe vegetarian?"
}

Response:
{
  "status": "success",
  "message": "Start by replacing chicken with...",
  "response_time": 4.5
}

ERROR Responses:
{
  "status": "danger",
  "message": "Unsafe request detected",
  "unsafe_mentions": ["spoiled ingredients"]
}

{
  "status": "error",
  "message": "Please ask recipe-related questions only"
}
```

#### 4. **GET /api/reset**
```
Purpose: Clear user session
Response:
{
  "status": "success",
  "message": "Session cleared",
  "ingredients": [],
  "filters": []
}
```

---

## 🛡️ Guardrails System

### Three-Layer Safety Architecture

```
┌─────────────────────────────────┐
│    User Ingredient/Message      │
├─────────────────────────────────┤
           ↓
┌─────────────────────────────────┐
│ Layer 1: SAFETY GUARDRAILS      │
│ • Spoiled food detection        │
│ • Poison/dangerous items        │
│ • Rotten ingredient check       │
│ Decision: 🔴 BLOCK or ✅ PASS   │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Layer 2: DIETARY GUARDRAILS     │
│ • Vegetarian filter checks      │
│ • Vegan conflict detection      │
│ • Allergy filter validation     │
│ Decision: ⚠️ WARN or ✅ PASS    │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│ Layer 3: CHATBOT GUARDRAILS     │
│ • Recipe-related question check │
│ • Topic validation              │
│ • Safety re-check               │
│ Decision: 🔴 BLOCK or ✅ PASS   │
└─────────────────────────────────┘
           ↓
┌─────────────────────────────────┐
│    Ollama LLM Processing        │
│    (Safe to call now)           │
└─────────────────────────────────┘
```

### Guardrail Examples

#### Safety: Dangerous Ingredients
```python
DANGEROUS_ITEMS = {
    'spoiled', 'rotten', 'poison', 'toxic',
    'mold', 'rat poison', 'pesticide',
    'expired food', 'contaminated'
}

# User input: "I have spoiled milk"
# Check: "spoiled" in DANGEROUS_ITEMS
# Result: 🔴 BLOCK - Return status='danger'
```

#### Dietary: Ingredient + Filter Conflicts
```python
DIETARY_CONFLICTS = {
    'vegetarian': ['chicken', 'beef', 'pork', 'fish', ...],
    'vegan': ['chicken', 'milk', 'egg', 'cheese', ...],
    'gluten-free': ['wheat', 'flour', 'bread', ...],
    'nut-free': ['peanuts', 'almonds', 'cashew', ...]
}

# User adds: chicken, then selects vegetarian filter
# Check: 'chicken' in DIETARY_CONFLICTS['vegetarian']
# Result: ⚠️ WARN - Show warning, still generate recipes
```

#### Chatbot: Non-Recipe Questions
```python
RECIPE_KEYWORDS = {
    'recipe', 'cook', 'make', 'prepare', 'ingredient',
    'instructions', 'how to', 'seasoning', 'bake', ...
}

# User: "What's the capital of France?"
# Check: No recipe keywords found
# Result: 🔴 BLOCK - "Please ask recipe-related questions"
```

---

## 📊 Response Time Reference

Typical performance on modern hardware:

| Operation | Time | Notes |
|-----------|------|-------|
| First recipe suggestion | 3-5 sec | Model loads on first call |
| Subsequent suggestions | 1-3 sec | Model already loaded |
| Chat response | 2-5 sec | Depends on response length |
| Safety check | <100ms | Instant |
| Dietary check | <100ms | Instant |

With GPU acceleration: 2-3x faster

---

## 🐛 Troubleshooting

### Problem: "Ollama is not running"

**Symptoms:**
```
Error: Ollama not available at http://localhost:11434
Connection refused
```

**Solutions:**
```bash
# 1. Start Ollama in another terminal
ollama serve

# 2. Verify connection
curl http://localhost:11434/api/tags

# 3. Check if port 11434 is available
# On Windows:
netstat -ano | findstr :11434

# On Mac/Linux:
lsof -i :11434
```

### Problem: "No model found"

**Symptoms:**
```
Error: No model loaded
list available models
```

**Solutions:**
```bash
# Download a model
ollama pull mistral

# List available
ollama list

# Use a different model
# Edit backend/app.py and change:
ollama = OllamaService(model="neural-chat")
```

### Problem: "Server running but frontend shows 'Cannot connect'"

**Symptoms:**
- Backend starts fine
- Frontend shows connection error

**Solutions:**
```bash
# 1. Check backend is actually running
# Should see: "Server running at http://localhost:5000"

# 2. Try accessing directly
curl http://localhost:5000/api/status

# 3. Check CORS is enabled (should be in app.py)
# Line should show: CORS(app)

# 4. Verify frontend URL
# Use: http://localhost:8000 (not file://)
```

### Problem: "Recipe generation is slow"

**Symptoms:**
- Takes 10+ seconds per request
- CPU at 100%

**Solutions:**
```bash
# 1. Use a lighter model
ollama pull neural-chat
# Edit backend to use neural-chat

# 2. Allocate more RAM
# Close other applications
# Ideal: 8GB free for model

# 3. Enable GPU acceleration
# In Ollama settings, enable GPU

# 4. Check system resources
# Task Manager → Performance → RAM/CPU usage
```

### Problem: "Dietary conflict not detecting correctly"

**Symptoms:**
- Added "chicken" + selected "vegetarian" → No warning

**Solutions:**
- Check spelling of ingredient and filter
- Open `guardrails.py` and verify `DIETARY_CONFLICTS` dict
- Clear browser cache (Ctrl+Shift+Del)
- Restart backend

---

## 📁 Project Structure

```
recipe-chatbot/
├── README.md                           # This file
├── ARCHITECTURE.md                     # System design details
├── GETTING_STARTED.md                  # Quick setup
├── TROUBLESHOOTING.md                  # Problem solutions
├── requirements.txt                    # Python dependencies
├── config.json                         # Configuration file
├── start.bat                           # Windows startup script
├── start.sh                            # Mac/Linux startup script
│
├── backend/
│   ├── app.py                          # 🎯 Main Flask server & routes
│   ├── guardrails.py                   # Safety, dietary, chatbot checks
│   ├── ollama_service.py               # Ollama API integration
│   │
│   ├── verified_india_recipes.json     # Recipe database
│   ├── kagglehub_indian_recipes.json   # Raw recipe data
│   ├── recipe_index.json               # Recipe lookup index
│   ├── Modelfile.recipes               # Ollama model definition
│   ├── ollama_recipe_system_prompt.txt # LLM system instructions
│   └── OLLAMA_INTEGRATION_GUIDE.md     # Ollama setup details
│
├── frontend/
│   └── index.html                      # 🎨 Web UI (all-in-one file)
│       • Ingredient input form
│       • Dietary filter tags
│       • Recipe list display
│       • Chat interface
│       • API communication
│
├── data/
│   ├── recipes.json                    # Augmented recipes
│   └── sample_recipes.csv              # Sample data
│
└── kaggle_data/                        # Original Kaggle datasets

Core Files (Must Keep):
- backend/app.py
- backend/guardrails.py
- backend/ollama_service.py
- frontend/index.html
- requirements.txt
```

---

## 🎨 Customization

### Change Language Model

Edit `backend/app.py`:
```python
ollama = OllamaService(model="neural-chat")  # Change this line
```

Available models: `mistral`, `neural-chat`, `tinyllama`, `dolphin-mixtral`, etc.

Check available: `ollama list`

### Add Recipes to Database

Recipes come from `backend/verified_india_recipes.json`. Edit this file to add more recipes.

### Modify Guardrails

Edit `backend/guardrails.py`:

**Add dangerous ingredient:**
```python
DANGEROUS_ITEMS = {
    'spoiled', 'your_new_item', ...
}
```

**Add dietary conflict:**
```python
DIETARY_CONFLICTS = {
    'your_filter': ['ingredient1', 'ingredient2', ...],
    ...
}
```

### Connect Ollama on Different Machine

Edit `backend/app.py`:
```python
ollama = OllamaService(base_url="http://192.168.1.100:11434")
```

---

## 💡 Performance Tips

| Tip | Impact | How |
|-----|--------|-----|
| **Use lighter model** | 3-5x faster | `ollama pull neural-chat` |
| **Enable GPU** | 10x faster | GPU settings in Ollama |
| **Allocate more RAM** | 2-3x faster | Close other apps, upgrade RAM |
| **Same machine** | Better | Run Ollama + Flask on same PC |
| **Warm up model** | First request fast | First request loads model into RAM |

---

## 📞 Support

For issues:
1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Review [ARCHITECTURE.md](ARCHITECTURE.md) for design details
3. See [OLLAMA_INTEGRATION_GUIDE.md](OLLAMA_INTEGRATION_GUIDE.md) for Ollama help

---

## 🎯 Key Takeaways

✅ **Fully offline** - No internet needed after setup  
✅ **Safe** - Three-layer guardrails system  
✅ **Fast** - Local processing, no cloud latency  
✅ **Private** - All data stays on your machine  
✅ **Customizable** - Add recipes, change models, modify filters  
✅ **Beginner-friendly** - Simple UI, clear process

---

**Ready to get started? → [Jump to Quick Start](#-quick-start-guide)**

### "No model found"
- Run: `ollama pull mistral` in terminal
- Wait for download to complete (~5GB)

### Backend crashes
- Check Python version: `python --version` (must be 3.8+)
- Reinstall dependencies: `pip install -r requirements.txt`

### Slow responses
- Use lighter model: `ollama pull neural-chat`
- Check if GPU is being used: Look for GPU indicators in Ollama startup

### CORS errors in console
- Backend CORS is enabled, but check if backend is running on correct port (5000)

## 📝 License

This project is provided as-is for educational and personal use.

## 🤝 Contributing

To extend this project:
- Add more recipes to the database
- Improve recipe matching algorithms
- Add user ratings/feedback system
- Create recipe categories (breakfast, dinner, desserts)
- Add nutrition information
- Implement recipe saving/favorites

## 📚 Resources

- [Ollama Documentation](https://ollama.ai)
- [Ollama Model Library](https://ollama.ai/library)
- [Flask Documentation](https://flask.palletsprojects.com)
- [Small Language Models Guide](https://huggingface.co/docs)

---

**Built with ❤️ for offline, local-first cooking inspiration**

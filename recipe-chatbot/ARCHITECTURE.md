# Recipe Recommendation Chatbot - Project Architecture

## 🎯 Project Overview

A complete offline recipe recommendation system that runs entirely locally using Ollama. No internet required after initial setup.

**Technology Stack:**
- Backend: Python + Flask
- Frontend: HTML5 + CSS3 + Vanilla JavaScript  
- LLM Engine: Ollama (with Mistral or other SLMs)
- No external APIs, no cloud dependencies

## 📐 Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                   User's Computer                        │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────────┐         ┌──────────────────────┐   │
│  │   Web Browser    │◄───────►│   Flask Backend      │   │
│  │  (localhost:     │         │  (localhost:5000)    │   │
│  │   8000)          │         │                      │   │
│  │  - index.html    │         │  - Recipe Engine     │   │
│  │  - Chat UI       │         │  - API Endpoints     │   │
│  │  - Ingredients   │         │  - State Management  │   │
│  │  - Recipes List  │         │                      │   │
│  └──────────────────┘         └──────────┬───────────┘   │
│                                          │                │
│                      ┌───────────────────┘                │
│                      │                                    │
│                      ▼                                    │
│              ┌──────────────────┐                         │
│              │  Ollama Engine   │                         │
│              │ (localhost:11434)│                         │
│              │                  │                         │
│              │ - Model Loading  │                         │
│              │ - Inference      │                         │
│              │ - Chat API       │                         │
│              └───────────┬──────┘                         │
│                          │                                │
│                          ▼                                │
│         ┌────────────────────────────┐                    │
│         │  Language Model (7B)       │                    │
│         │  - Mistral                 │                    │
│         │  - Running in RAM/GPU      │                    │
│         │  - ~5-7GB storage          │                    │
│         └────────────────────────────┘                    │
│                                                           │
└─────────────────────────────────────────────────────────┘

All components run locally. No external connections required.
```

## 🔧 Core Components

### 1. Frontend (`frontend/index.html`)

**Responsibilities:**
- Beautiful, responsive web UI
- Ingredient input and management
- Dietary filter selection
- Recipe list display
- Chat interface
- API communication

**Key Features:**
- Pure HTML/CSS/JavaScript (no frameworks)
- Real-time ingredient tags
- Responsive grid layout (desktop/mobile)
- Color-coded messaging system
- Fallback for offline mode

**User Flow:**
```
User enters ingredients → Added to tags → Synced to backend
           ↓
         (Optional) Select dietary filters
           ↓
       Click "Find Recipes" → API call → Display results
           ↓
      Chat with assistant → Send message → Get suggestions
```

### 2. Backend  (`backend/app.py`)

**Responsibilities:**
- Flask REST API server
- Session state management
- Route handling
- Error handling
- Service orchestration

**Key Endpoints:**
- `GET /api/health` - Check Ollama status
- `POST /api/ingredients` - Store user ingredients
- `GET /api/filters` - Get available filters
- `POST /api/filters` - Set active filters
- `GET /api/recipes` - Get recommendations
- `POST /api/chat` - Chat with assistant
- `POST /api/reset` - Clear session

**Architecture Pattern:**
```python
Request → Route Handler → Service Layer → Response
                ↓
         Recipe Engine / Ollama Client
                ↓
         Business Logic / LLM Inference
```

### 3. Recipe Engine (`backend/recipe_engine.py`)

**Responsibilities:**
- Recipe database management
- Ingredient matching algorithm
- Dietary filter application
- Recipe ranking/scoring
- Missing ingredient calculation

**Key Algorithms:**

**Ingredient Matching:**
```
Match Score = (Matching Ingredients / Total Recipe Ingredients) × 100

Example:
- User has: chicken, rice, salt
- Recipe needs: chicken, rice, salt, garlic, onion
- Match: 3 / 5 = 60% match
```

**Dietary Filtering:**
```
For each recipe:
  For each active dietary filter:
    Check recipe ingredients against forbidden keywords
    If any match found → Recipe filtered out
    Otherwise → Include in recommendations
```

**Recipe Ranking:**
```
Sort by:
  1. Match Score (highest first)
  2. Missing Count (fewest missing first)
  
Result: Most feasible recipes appear at top
```

### 4. Ollama Client (`backend/ollama_client.py`)

**Responsibilities:**
- HTTP communication with Ollama
- Model management
- Response generation
- Error handling
- Connection verification

**Workflow:**
```
User Message
    ↓
Format as prompt/chat-message
    ↓
Send to Ollama HTTP API
    ↓
Ollama passes to loaded model
    ↓
Model generates response
    ↓
Return to user
    ↓
All processing happens locally
```

## 💾 Data Flow

### Ingredient Addition Flow
```
User Input (browser)
    ↓
JavaScript validation
    ↓
POST /api/ingredients
    ↓
Backend stores in state.current_ingredients
    ↓
Recipe Engine updates user_ingredients set
    ↓
Frontend updates UI tags
```

### Recipe Recommendation Flow
```
User clicks "Find Recipes"
    ↓
GET /api/recipes
    ↓
Recipe Engine loads database
    ↓
For each recipe:
  - Apply dietary filters
  - Calculate match score
  - Find missing ingredients
    ↓
Sort by match + missing count
    ↓
Return top 10 with scores
    ↓
Frontend displays ranked list
```

### Chat Flow
```
User sends message
    ↓
Add to conversation history
    ↓
Combine with context:
  - Current ingredients
  - Active filters
  - System prompt
    ↓
POST to Ollama Chat API
    ↓
Model generates response (offline)
    ↓
Add to history
    ↓
Return to user
    ↓
Fallback: Generate from recipes if Ollama unavailable
```

## 🎛️ Configuration

### Dietary Restrictions (`config.json`)

Each restriction has:
- `name`: Display name  
- `keywords`: Ingredients to exclude (substring matching)
- `description`: User-friendly description

**Extensibility:**
```json
"future_filter": {
  "exclude_keywords": [
    "ingredient_pattern1",
    "ingredient_pattern2"
  ]
}
```

### Model Selection

**Edit in `backend/app.py`:**
```python
self.model = "mistral"  # Change to other models
```

**Available Options:**
- `mistral` - Best quality (12GB RAM needed)
- `neural-chat` - Fast conversational (8GB RAM)
- `tinyllama` - Ultra-light (2GB RAM)
- `dolphin-mixtral` - Very capable (20GB+ RAM)

### Performance Tuning

**Ollama environment variables:**
```bash
# Increase context window
set OLLAMA_CONTEXT=8192

# Enable GPU  
set OLLAMA_GPU=1

# Set number of threads
set OLLAMA_NUM_THREADS=8
```

## 🔐 Security Considerations

- **Offline First**: No personal data transmitted
- **Local Processing**: All inference happens locally
- **No API Keys**: No external service dependencies
- **CORS Enabled**: Only local browser can access
- **Input Sanitization**: HTML escaping for chat messages

## 📊 Performance Characteristics

### Latency
- First response: 8-15s (model loading)
- Subsequent: 2-5s per response
- Recipe fetch: <200ms
- UI operations: <50ms

### Resource Usage
- Model: 5-7GB disk + 1-4GB RAM
- Python process: 100-300MB
- Browser: 50-150MB
- Ollama: 2-5GB RAM (depends on model)

### Scalability
- Single user: ✅
- Multiple concurrent users: ⚠️ (needs threading)
- Mobile: ✅ (via responsive design)

## 🚀 Deployment Options

### Local Development
```bash
python backend/app.py
# Open frontend/index.html
```

### Local Network
```bash
python backend/app.py --host 0.0.0.0 --port 5000
# Access from: http://<ip>:5000
```

### Docker (Future)
```dockerfile
FROM python:3.10-slim
# Install Ollama, dependencies, run services
```

### Raspberry Pi
```bash
# Works with tinyllama model
# ~500MB memory overhead
```

## 🔄 Extension Points

### Add New Recipes
Edit `recipe_engine.py` → `_load_recipe_database()`

### Add Dietary Filters  
Edit `recipe_engine.py` → `DIETARY_FILTERS` dict

### Add Chat Features
Edit `app.py` → `/api/chat` endpoint

### Persistent Storage
Modify `State` class to use SQLite instead of memory

### User Authentication
Add session management / JWT tokens

### Advanced Matching
Implement fuzzy ingredient matching, ingredient substitutions

## 📋 File Reference

```
recipe-chatbot/
├── README.md ..................... Project documentation
├── GETTING_STARTED.md ............ Quick start guide
├── requirements.txt ............. Python dependencies
├── config.json ................... Configuration settings
├── start.bat ..................... Windows launcher
├── start.sh ...................... Linux/Mac launcher
│
├── backend/ ....................... Python API server
│   ├── app.py .................... Flask app + routes
│   ├── ollama_client.py .......... Ollama integration
│   ├── recipe_engine.py .......... Recipe logic
│   └── __init__.py .............. Package marker
│
├── frontend/ ...................... Web UI
│   └── index.html ................ Single-page app
│
└── data/ .......................... Data directory
    └── (reserved for recipes.json, etc.)
```

## 🎓 Learning Outcomes

This project teaches:

1. **LLM Integration**: How to use local models via APIs
2. **Full-Stack Web**: Frontend + Backend + Services
3. **Python Web Dev**: Flask, API design, error handling
4. **Algorithmic Thinking**: Matching, scoring, filtering
5. **Offline-First Design**: Privacy, reliability, resilience

## 📚 Related Technologies

- **Ollama**: Local LLM inference engine
- **Mistral**: Open-source 7B parameter model
- **Flask**: Python web microframework
- **CORS**: Cross-Origin Resource Sharing

## 🔮 Future Enhancements

- [ ] Recipe database from JSON file
- [ ] User ratings and favorites
- [ ] Nutrition analysis
- [ ] Recipe images
- [ ] Cooking timers
- [ ] Grocery list export
- [ ] Multi-language support
- [ ] Voice input/output
- [ ] Mobile app wrapper
- [ ] Docker containerization

---

**Built with ❤️ for offline, local-first AI applications**

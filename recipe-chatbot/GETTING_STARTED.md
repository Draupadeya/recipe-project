# Getting Started - Recipe Recommendation Chatbot

Quick setup guide to get the chatbot running in 5 minutes.

## Prerequisites Check

Before starting, make sure you have:

- [ ] Windows 10+, macOS 10.12+, or Linux (Ubuntu 20.04+)
- [ ] At least 4GB RAM (8GB recommended)
- [ ] 10GB free disk space (for models)
- [ ] Active internet connection (for downloading Ollama and models only)

## Step-by-Step Setup

### 1️⃣ Install Ollama  (5 min)

Ollama is the local inference engine that runs language models offline.

**Windows:**
- Download: https://ollama.ai/download/windows
- Run installer, follow prompts
- Verify: Open Command Prompt and run `ollama --version`

**macOS:**
- Download: https://ollama.ai/download/mac
- Run installer
- Verify: Open Terminal and run `ollama --version`

**Linux:**
```bash
curl https://ollama.ai/install.sh | sh
ollama --version
```

### 2️⃣ Download a Language Model  (10-30 min)

Open a terminal and download the recommended lightweight model:

```bash
ollama pull mistral
```

**Model Options:**
- `mistral` (7B) ⭐ **Recommended** - Best balance of quality & speed
- `neural-chat` (7B) - Fast, conversational
- `tinyllama` (1B) - Ultra lightweight, needs <2GB
- `dolphin-mixtral` (8x7B) - More capable but slower

The first run takes time as it downloads the model (~5-7GB for Mistral).

### 3️⃣ Start Ollama Server  (1 min)

Keep a terminal window open with Ollama running:

```bash
ollama serve
```

You should see:
```
listening on 127.0.0.1:11434
```

**Leave this running** while using the chatbot.

### 4️⃣ Install Python Dependencies  (2 min)

```bash
cd recipe-chatbot
pip install -r requirements.txt
```

### 5️⃣ Start the Backend  (1 min)

Open a **new** terminal window:

```bash
cd recipe-chatbot
python backend/app.py
```

You should see:
```
🍳 Recipe Recommendation Chatbot Backend
----------------------------------------
Starting Flask server...
Server running at http://localhost:5000
```

### 6️⃣ Open the Web Interface  (30 sec)

**Option A: Simple (Works with file://)**
```
Open frontend/index.html directly in your browser
```

**Option B: Better (with local server)**
```bash
cd frontend
python -m http.server 8000
```
Then open: `http://localhost:8000`

### ✅ You're Done!

The chatbot is now running with:
- 🔵 Web UI at `http://localhost:8000` (or `file:///.../frontend/index.html`)
- 🟢 API Backend at `http://localhost:5000`
- 🟡 Ollama at `http://localhost:11434`

## Automated Startup

On Windows, use the launcher:
```bash
start.bat
```

On macOS/Linux:
```bash
chmod +x start.sh
./start.sh
```

## Quick Tips

### 📱 First-Time Usage

1. Start typing ingredients (e.g., "chicken", "tomato", "garlic")
2. Click the dietary filter tags to enable filters
3. Click "Find Recipes" to see suggestions
4. Chat with the assistant for tips

### 🚀 Performance Improvements

- **Faster responses:** Switch to `neural-chat` model
  ```bash
  ollama pull neural-chat
  # then edit backend/app.py: self.model = "neural-chat"
  ```

- **Enable GPU:** Ollama auto-detects GPU. Make sure drivers are up-to-date
- **More memory:** Allocate more RAM to Ollama in settings

### 🆘 Common Issues

**"Can't connect to Ollama"**
- Make sure `ollama serve` is running in a terminal
- Check firewall isn't blocking localhost:11434

**"No responses from chatbot"**
- Wait a few seconds - first response takes longer as model loads
- Check backend console for errors
- Restart backend with `python backend/app.py`

**"Slow responses"**
- Model is loading to RAM - first use is slow
- Check CPU usage - might be saturated
- Try smaller model: `neural-chat` or `tinyllama`

**"Model download stuck"**
- Check internet connection
- Try again: `ollama pull mistral`
- Can take 5-10 minutes on slower connections

## What's Running

```
User Browser (localhost:8000)
         ↓
   Frontend UI (index.html)
         ↓
Flask Backend (localhost:5000)
         ↓
     Ollama (localhost:11434)
         ↓
  Mistral 7B
(running locally, no internet)
```

## Next Steps

Once running, try:

1. **Add ingredients**: "chicken rice onion garlic"
2. **Enable filters**: Click "Vegetarian" or "Vegan"
3. **Get recipes**: Click "Find Recipes"
4. **Chat**: Ask "What can I make with chicken and rice?" or "How do I substitute dairy?"
5. **Customize**: Edit backend/recipe_engine.py to add your own recipes

## Support

- **Ollama Help:** https://ollama.ai
- **Python Issues:** https://python.org/help
- **Model Info:** https://ollama.ai/library

---

Enjoy your offline recipe assistant! 🍳

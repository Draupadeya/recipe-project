# Troubleshooting Guide

## Common Issues and Solutions

### 🔴 Backend Issues

#### "Backend not available. Start the server..."

**Problem:** Flask backend is not running or not accessible.

**Solutions:**
1. Make sure you ran: `python backend/app.py`
2. Check that port 5000 is not in use:
   ```bash
   # Windows
   netstat -ano | findstr :5000
   
   # Mac/Linux  
   lsof -i :5000
   ```
3. Kill process on that port if needed
4. Restart with: `python backend/app.py`

---

#### "ModuleNotFoundError: No module named 'flask'"

**Problem:** Python dependencies not installed.

**Solutions:**
```bash
# Install dependencies
pip install -r requirements.txt

# Or if that fails:
pip install Flask Flask-CORS requests python-dotenv
```

Make sure you're using Python 3.8+:
```bash
python --version
```

---

### 🔴 Ollama Issues

#### "Ollama not found" or "⚠ Ollama is not running"

**Problem:** Ollama connection error.

**Check Connection:**
1. Make sure Ollama is installed:
   ```bash
   ollama --version
   ```

2. Start Ollama server in a new terminal:
   ```bash
   ollama serve
   ```
   
   Should show: `listening on 127.0.0.1:11434`

3. Test connection:
   ```bash
   curl http://localhost:11434/api/tags
   ```
   Should return JSON with model list.

**If still fails:**
- Check firewall isn't blocking localhost:11434
- Restart Ollama: `ollama serve`
- Reinstall Ollama from https://ollama.ai

---

#### "No model found" or "Error: model not found"

**Problem:** Ollama has no language model downloaded.

**Solutions:**
1. Download a model:
   ```bash
   ollama pull mistral
   ```

2. Wait for download to complete (~5-7GB, 10-30 minutes)

3. Verify it's installed:
   ```bash
   ollama list
   ```
   Should show the model

4. Restart Ollama:
   ```bash
   ollama serve
   ```

**Alternative lighter models if download fails:**
```bash
ollama pull neural-chat    # Faster
ollama pull tinyllama      # Ultra-light
```

---

#### Responses are very slow

**Problem:** Model is generating slowly.

**Causes & Solutions:**

1. **First response is always slow** - model loads to RAM (normal)
   - Wait 10-15 seconds for first response
   - Subsequent responses should be 2-5 seconds

2. **Running on CPU** - switch to GPU or lighter model
   - Check GPU support: https://ollama.ai/
   - Update drivers
   - Or use lighter model: `ollama pull neural-chat`

3. **System is slow** - insufficient resources
   - Close other applications
   - Check RAM usage: 
     - Windows: Task Manager
     - Mac/Linux: `top` or `htop`
   - Use lighter model

4. **Wrong model selected** - edit `backend/app.py`:
   ```python
   self.model = "neural-chat"  # Change this
   ```

---

#### "Model generation timeout"

**Problem:** Response takes too long (>300 seconds).

**Solutions:**
1. Backend has 300s timeout by default - increase in `app.py`:
   ```python
   response = requests.post(
       ...,
       timeout=600  # Increase to 600s
   )
   ```

2. Use lighter, faster model:
   ```bash
   ollama pull neural-chat
   ```

3. Check system isn't overloaded (CPU at 100%)

---

### 🔴 Frontend Issues

#### "Failed to fetch" or CORS errors

**Problem:** Browser can't reach backend API.

**Causes:**
1. Backend not running at `http://localhost:5000`
2. CORS not enabled

**Solutions:**
1. Verify backend is running:
   ```bash
   curl http://localhost:5000/api/health
   ```

2. Check URL in browser console:
   - Open DevTools: F12 or Ctrl+Shift+I
   - Check Network tab
   - See what URL it's trying to reach

3. CORS is enabled in `app.py`, but verify:
   ```python
   from flask_cors import CORS
   CORS(app)  # Should be present
   ```

---

#### Ingredients aren't being saved

**Problem:** Tags disappear after adding.

**Solutions:**
1. Check browser console for errors: F12 → Console
2. Make sure backend is running
3. Check network tab to see if request succeeded
4. Try different browser (Firefox, Chrome, Edge)

---

#### Chat not working

**Problem:** Chat messages disappear or don't get responses.

**Causes & Solutions:**

1. **Ollama not running**
   - Start Ollama: `ollama serve`
   - Backend has fallback mode but works better with Ollama

2. **Can't connect to backend**
   - Check if `http://localhost:5000/api/health` returns data
   - Restart backend

3. **Model is loading**
   - First chat might take 15+ seconds
   - Be patient, don't send multiple messages

4. **Check backend logs**
   - Look at terminal where `python backend/app.py` runs
   - Should show chat messages being processed

---

### 🔴 Specific Errors

#### "Connection refused" on startup

**Problem:** Can't connect to Ollama or backend.

**Check each service:**
```bash
# Check Ollama
curl http://localhost:11434/api/tags

# Check Backend (if running)
curl http://localhost:5000/api/health

# Check if ports are in use
# Windows:
netstat -ano | findstr ":11434\|:5000"

# Mac/Linux:
lsof -i :11434,5000
```

---

#### "Recipe Engine Error" in browser

**Problem:** Backend error processing recipes.

**Solutions:**
1. Check backend console for error message
2. Make sure you have ingredients added
3. Refresh page: Ctrl+F5
4. Restart backend and Ollama
5. Check `recipe_engine.py` for errors

---

#### "Out of Memory" error

**Problem:** System running out of RAM.

**Causes:**
- Model too large for available RAM
- Multiple applications running

**Solutions:**
1. Close unnecessary applications
2. Use lighter model:
   ```bash
   ollama pull tinyllama
   ```

3. Increase available memory

**System Requirements:**
- Minimum: 4GB RAM (with tinyllama)
- Recommended: 8GB (with mistral)  
- Optimal: 16GB+ (with larger models)

---

### 🟡 Performance Tips

#### Chat responses are generic

**Problem:** Model not giving good recipe suggestions.

**Reasons & Fixes:**
1. **Model doesn't understand context** - Normal for small models
2. **Ingredients not being sent** - Check network tab
3. **System prompt not working** - Check `app.py` SYSTEM_PROMPT

**Improve:**
- Add more specific ingredients
- Use exact terms ("chicken" not "poultry")
- Ask specific questions
- Switch to better model (if resources allow)

---

#### Web interface is slow

**Problem:** UI is sluggish or freezes.

**Solutions:**
1. Clear browser cache: Ctrl+Shift+Delete
2. Disable extensions that might interfere
3. Use different browser
4. Check if backend is slow (likely cause)
5. Reduce operations (fewer recipes, simpler queries)

---

### 🟢 Verification Checklist

Run this to verify everything is working:

```bash
# 1. Check Python
python --version  # Should be 3.8+

# 2. Check Ollama  
ollama --version

# 3. Check dependencies
pip list | grep Flask

# 4. Check Ollama running
curl http://localhost:11434/api/tags

# 5. Check model installed
ollama list  # Should show at least one model

# 6. Check backend runs
python backend/app.py  # Should start without errors

# 7. Check backend responds
curl http://localhost:5000/api/health
```

All should succeed. If any fails, fix that before proceeding.

---

### 📞 Still Having Issues?

1. **Check logs**:
   - Backend: Look at terminal output
   - Browser: F12 → Console tab
   - Ollama: Look at Ollama window

2. **Search for error message**:
   - Take the error and search for it
   - Usually found on Stack Overflow or Github

3. **Try fresh start**:
   ```bash
   # Stop all services
   # Kill Ollama terminal
   # Kill Backend terminal
   # Restart:
   ollama serve  # Terminal 1
   python backend/app.py  # Terminal 2
   ```

4. **Reduce complexity**:
   - Add fewer ingredients
   - Don't use filters first
   - Use lighter model
   - Close other applications

5. **Check requirements**:
   - Do you have 4GB+ RAM?
   - Is disk space available?
   - Is internet working (for initial setup)?

---

### 🆘 Advanced Debugging

Enable debug logging:

**backend/app.py:**
```python
app.run(debug=True)  # Already set
```

**Browser Console:**
```javascript
// In browser console (F12):
localStorage.debug = '*'  // Enable all debug
```

**Ollama debug:**
```bash
# Run with debug output
OLLAMA_DEBUG=1 ollama serve
```

---

**Still stuck? The community can help:**
- Ollama: https://github.com/ollama/ollama/issues
- Flask: https://flask.palletsprojects.com/
- Python: https://stackoverflow.com/questions/tagged/python

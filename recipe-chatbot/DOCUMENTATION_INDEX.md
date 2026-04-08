# 📚 Documentation Index

Welcome! Here's a guide to all documentation to help you navigate based on your needs.

## 🚀 Just Want to Use It? (5 min)

→ **Start here:** [GETTING_STARTED.md](GETTING_STARTED.md)

Quick step-by-step to get running:
1. Install Ollama
2. Download a model
3. Start the backend
4. Open the UI
5. Done!

---

## 🔧 First Time? Need Setup Help?

→ **Read:** [GETTING_STARTED.md](GETTING_STARTED.md)

This walks through:
- Prerequisites check
- Installing Ollama
- Downloading language model
- Starting all services
- Automated launchers
- First-time tips

---

## 🎯 What Can This Do? Features & Usage?

→ **Read:** [README.md](README.md)

Comprehensive guide including:
- Feature overview
- System requirements
- Installation instructions
- API endpoints
- Customization options
- Troubleshooting
- Contributing ideas

---

## 📡 How Does It Work? (Technical)

→ **Read:** [ARCHITECTURE.md](ARCHITECTURE.md)

Deep technical dive:
- System architecture diagram
- Component responsibilities
- Data flow explanations
- Algorithm details
- Configuration options
- Performance characteristics
- Deployment options
- Extension points

---

## 🆘 Something Broken? Not Working?

→ **Read:** [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

Common issues & solutions:
- Backend errors
- Ollama connection issues
- Frontend not working
- Performance problems
- Specific error messages
- Verification checklist
- Debug instructions

---

## 📊 Project Overview?

→ **Read:** [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

Quick reference:
- What's included summary
- File structure overview
- Quick reference table
- Key features highlight
- System requirements
- Technology stack
- First-time setup checklist

---

## 🎓 Learning Path

**Complete Beginner:**
1. [GETTING_STARTED.md](GETTING_STARTED.md) - 5 min
2. Use the UI - 10 min
3. [README.md](README.md) - 15 min

**Curious About Tech:**
1. [README.md](README.md) - Understand what it does
2. [ARCHITECTURE.md](ARCHITECTURE.md) - Understand how it works
3. `backend/app.py` - Read the code

**Developer/Contributor:**
1. All files above
2. [ARCHITECTURE.md](ARCHITECTURE.md) - Extension points
3. Edit `backend/recipe_engine.py` - Add recipes
4. Customize UI in `frontend/index.html`

---

## 📋 File Contents At a Glance

| File | Length | Best For | Time |
|------|--------|----------|------|
| [GETTING_STARTED.md](GETTING_STARTED.md) | ~250 lines | Setup & first use | 5 min |
| [README.md](README.md) | ~600 lines | Complete overview | 20 min |
| [ARCHITECTURE.md](ARCHITECTURE.md) | ~400 lines | Technical details | 30 min |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | ~350 lines | When stuck | 5-10 min |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | ~250 lines | Quick reference | 10 min |

---

## 🎯 Quick Answers

**Q: How do I start?**  
A: Run `start.bat` (Windows) or `./start.sh` (Mac/Linux)
→ Details in [GETTING_STARTED.md](GETTING_STARTED.md)

**Q: What do I need?**  
A: Ollama, Python 3.8+, 4GB RAM, 10GB disk
→ Details in [README.md](README.md)

**Q: How does it work?**  
A: Local LLM + recipe database + ingredient matching
→ Details in [ARCHITECTURE.md](ARCHITECTURE.md)

**Q: Something's broken!**  
A: See the error in [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

**Q: How do I add recipes?**  
A: Edit `backend/recipe_engine.py`
→ Instructions in [README.md](README.md#-customization)

**Q: Can I run it offline?**  
A: Yes! All processing happens locally after setup
→ Details in [ARCHITECTURE.md](ARCHITECTURE.md)

**Q: What languages models does this support?**  
A: Any Ollama model works. Tested with: Mistral, Neural-Chat, TinyLlama
→ Details in [README.md](README.md)

---

## 🔑 Key Documentation Sections

### Setup & Configuration
- [GETTING_STARTED.md](GETTING_STARTED.md) - Initial setup
- [README.md](README.md#-quick-start) - Detailed setup
- [README.md](README.md#-customization) - Configuration

### Usage & Features
- [README.md](README.md#-features) - Feature list
- [README.md](README.md#-how-to-use) - How to use
- [README.md](README.md#-api-endpoints) - API reference

### Technical Information
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- [ARCHITECTURE.md](ARCHITECTURE.md#-core-components) - Component details
- [ARCHITECTURE.md](ARCHITECTURE.md#-extension-points) - Customization

### Problem Solving
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md#-verification-checklist) - Verification
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md#-advanced-debugging) - Advanced debug

---

## 💻 Code Files

### Frontend
- **`frontend/index.html`** - Complete web UI
  - Single HTML file
  - No external dependencies
  - Responsive design
  - Built-in CSS & JavaScript

### Backend
- **`backend/app.py`** - Flask REST API
  - Service routing
  - State management
  - API endpoints
  
- **`backend/ollama_client.py`** - Ollama integration
  - LLM communication
  - Model management
  
- **`backend/recipe_engine.py`** - Recipe logic
  - Ingredient matching
  - Dietary filtering
  - Recipe ranking

### Configuration
- **`config.json`** - Settings
- **`requirements.txt`** - Python dependencies
- **`start.bat`** / **`start.sh`** - Launchers

---

## 🎓 Learning Resources Embedded

Each documentation file includes:

**GETTING_STARTED.md:**
- Step-by-step instructions
- Prerequisites checklist
- Common first-time issues

**README.md:**
- Feature explanation
- API documentation
- Customization examples
- Troubleshooting section

**ARCHITECTURE.md:**
- System diagrams
- Algorithm explanations
- Code patterns
- Performance metrics

**TROUBLESHOOTING.md:**
- Error explanations
- Root cause analysis
- Solution steps
- Verification checklist

---

## 🚀 Got 5 Minutes?

1. Read [GETTING_STARTED.md](GETTING_STARTED.md) (2 min)
2. Follow the steps (3 min)
3. Try the app!

---

## 🎯 Start Now!

**Choose your path:**

- 🏃 **Just run it?** → [GETTING_STARTED.md](GETTING_STARTED.md)
- 📖 **Full guide?** → [README.md](README.md)
- 🔍 **How it works?** → [ARCHITECTURE.md](ARCHITECTURE.md)
- 🆘 **Something broken?** → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- 📋 **Overview?** → [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

---

**All documentation is local. No internet required. Enjoy!** 🍳


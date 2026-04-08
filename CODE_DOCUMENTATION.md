# CHEF INTELLIGENCE - CODE DOCUMENTATION GUIDE
# ==============================================

## TABLE OF CONTENTS
1. Project Architecture Overview
2. File-by-File Guide with Comments
3. Data Flow Explanation
4. Guardrails System Explained
5. How to Understand the Code

---

## 1. PROJECT ARCHITECTURE OVERVIEW

### Three Main Components:
```
USER INTERFACE (Frontend)
        ↓ HTTP Requests
FLASK BACKEND (Backend)
        ↓ Calls
OLLAMA AI (Local LLM)
```

### Files Structure:
```
recipe-chatbot/
├── frontend/
│   └── index.html          # User interface (HTML/CSS/JavaScript)
├── backend/
│   ├── app.py              # Flask server (handles API requests)
│   ├── guardrails.py       # Safety & validation system
│   ├── ollama_service.py   # Ollama connection & AI calls
│   └── kagglehub_indian_recipes.json  # Recipe database
```

---

## 2. GUARDRAILS.PY - COMPLETE CODE EXPLANATION

### CLASS 1: DietaryGuardrails
**Purpose:** Prevent incompatible ingredient + dietary filter combinations

**Dictionary: DIETARY_CONFLICTS**
Maps each filter to conflicting ingredients:
```python
DIETARY_CONFLICTS = {
    'vegetarian': ['chicken', 'meat', 'fish', 'seafood'],
    'vegan': ['chicken', 'meat', 'milk', 'yogurt', 'cheese'],
    'nut free': ['cashew', 'almonds', 'peanuts'],
    'gluten free': ['wheat', 'flour', 'bread', 'pasta'],
}
```

**Whitelist: INGREDIENT_WHITELIST**
Safe ingredients that contain conflicting keywords but are NOT dangerous:
```python
INGREDIENT_WHITELIST = [
    'chickpeas',      # Contains "chicken" but is VEGETARIAN ✓
    'eggplant',       # Contains "egg" but is VEGETARIAN ✓
    'garlic',         # Safe ingredient
]
```

**Method: check_dietary_compatibility(ingredients, filters)**
```
HOW IT WORKS:
1. User adds ingredients: ['chickpeas', 'wheat', 'tomato']
2. User selects filter: 'vegetarian'
3. Function checks: Does 'vegetarian' filter have conflicts?
4. Scans each ingredient against conflict list
5. CHICKPEAS → Check whitelist first → SAFE (skip check)
6. WHEAT → No conflict with 'vegetarian'
7. TOMATO → No conflict with 'vegetarian'
8. Result: ✅ compatible=True (no conflicts found)

EXAMPLE CONFLICT:
1. User adds: ['chicken', 'rice']
2. Filter: 'vegetarian'
3. Check: Does 'vegetarian' filter conflict with 'chicken'?
4. YES! 'chicken' is in conflict list
5. Result: ⚠️ compatible=False (conflict detected)
```

---

### CLASS 2: ChatbotGuardrails
**Purpose:** Ensure Sous-Chef AI only answers recipe-related questions

**Lists:**
- RECIPE_KEYWORDS: Words indicating recipe questions (recipe, cook, ingredients, etc.)
- REJECT_PATTERNS: Words indicating non-recipe questions (weather, politics, stocks, etc.)

**Method: is_recipe_related(question)**
```
PROCESS:
1. User asks: "What is the weather?"
2. Check reject patterns → FOUND "weather"
3. Result: is_recipe_related=False (reject immediately)
4. Bot response: "I only help with recipes!"

EXAMPLE 2:
1. User asks: "How do I make biryani?"
2. Check reject patterns → Not found
3. Count recipe keywords → Found: "make"
4. Add to confidence score
5. Result: is_recipe_related=True (allow question)
```

---

### CLASS 3: SafetyGuardrails
**Purpose:** Prevent dangerous ingredients, spoiled items, toxic substances

**Dictionary: DANGEROUS_ITEMS**
```python
DANGEROUS_ITEMS = {
    'spoiled': ['rotten', 'expired', 'moldy', 'bad'],
    'poison': ['arsenic', 'cyanide', 'bleach', 'acid'],
    'dangerous_animals': ['snake', 'rat', 'mouse', 'insect'],
    'unsafe_plants': ['hemlock', 'nightshade'],
    'human_items': ['flesh', 'blood', 'organ'],
    'non_edible': ['plastic', 'glass', 'metal'],
}
```

**Method: check_ingredient_safety(ingredients)**
```
PROCESS (WORD BOUNDARY MATCHING):

Multi-word items (e.g., "sour milk"):
- Check if "sour milk" exists as complete phrase
- "sour milk" → FOUND → Mark as unsafe ✗

Single-word items (e.g., "rat"):
- Use \b word boundaries to match complete words only
- "rat" matches: "rat poison" ✓
- "rat" does NOT match: "paratha" ✓
- This prevents false positives!

EXAMPLE:
1. User adds: ["spoiled milk", "rice"]
2. Check "spoiled milk" → FOUND in spoiled list → UNSAFE ✗
3. Result: safe=False, show danger alert 🚫
4. Recipe generation BLOCKED

EXAMPLE 2:
1. User asks: "Recipe with aloo paratha"
2. Check for "rat" using word boundaries
3. "rat" found in "pa-RAT-ha"? NO (not a word boundary)
4. Result: safe=True ✓
```

---

## 3. APP.PY - FLASK BACKEND ROUTES

### INITIALIZATION
```python
app = Flask(__name__)           # Create Flask app
CORS(app)                       # Enable cross-origin requests
ollama = OllamaService()        # Connect to Ollama
user_ingredients = set()        # Store user's ingredients
user_dietary_filters = set()    # Store user's dietary filters
```

### ROUTE 1: /api/ingredients (POST)
**Purpose:** Accept ingredients, check safety, suggest recipes

**Flow:**
```
REQUEST:
{
  "ingredients": ["rice", "chicken", "tomato"],
  "dietary_filters": ["vegetarian"]
}

PROCESSING:
1. GUARDRAIL 0: Check ingredient safety
   → Pass? Continue. Fail? Return 'danger' status
   
2. GUARDRAIL 1: Check dietary conflicts
   → Chicken + Vegetarian = CONFLICT
   → Return 'warning' status
   
3. Call Ollama for recipe suggestions
   → Wait for AI response (up to 5 minutes)
   
4. Parse response into recipe list

RESPONSE:
{
  "status": "warning",
  "message": "⚠️ Dietary Conflict: 'chicken' conflicts with vegetarian",
  "recipes": [
    {"name": "Aloo Paratha", "time": 30, "difficulty": "Easy"},
    {"name": "Dal Tadka", "time": 25, "difficulty": "Easy"}
  ]
}
```

### ROUTE 2: /api/chat (POST)
**Purpose:** Answer detailed questions about recipes

**Flow:**
```
REQUEST:
{
  "message": "Tell me full details about Dal Makhani"
}

PROCESSING:
1. GUARDRAIL 1: Check for dangerous items in message
   → Check if message mentions poison, spoiled items, etc.
   → "rat poison" detected? BLOCK (return 'danger')
   → "paratha" mentioned? SAFE (no false positive)
   
2. GUARDRAIL 2: Check if recipe-related
   → Count recipe keywords
   → Return response or rejection message
   
3. Call Ollama chat endpoint
   → Send question + system prompt
   → Wait for AI response (up to 5 minutes)
   
4. Return response

RESPONSE:
{
  "status": "success",
  "response": "Dal Makhani is a rich Indian curry with black lentils...",
  "time_seconds": 45.2
}
```

### ERROR HANDLING
All errors return **status 200** with JSON (not 500):
```python
# GOOD: Returns JSON with error details
return jsonify({
    'status': 'error',
    'message': 'Failed to process request'
}), 200

# NEVER RETURNS BLANK 500s ✓
# This ensures frontend always gets useful error info
```

---

## 4. OLLAMA_SERVICE.PY - AI INTEGRATION

### Connection Setup
```python
def __init__(self):
    # Connect to local Ollama instance
    self.base_endpoint = "http://127.0.0.1:11434"
    self.model = "recipe-chef:latest"
```

### Method: suggest_recipe_names(ingredients, filters)
```
PURPOSE: Get quick recipe suggestions (for left panel)

TIMEOUT: 90 seconds

PROCESS:
1. Build prompt explaining user's ingredients and dietary needs
2. Send to Ollama model: "Suggest 3 recipes"
3. Ollama returns formatted recipe names
4. Parse response into structured data
5. Return list of recipes with:
   - name: "Aloo Paratha"
   - time: "30 mins"
   - difficulty: "Easy"
   - dietary: "Vegetarian"
```

### Method: get_recipe_details(recipe_name, ingredients)
```
PURPOSE: Get full recipe details (for chat)

TIMEOUT: 120 seconds

RETURNS:
- Recipe title
- Cooking time & difficulty
- Complete ingredient list with quantities
- Step-by-step procedure
- Nutritional info
- Ingredient substitutes
- Chef's tips
```

### Method: chat(question, context)
```
PURPOSE: Answer recipe questions

TIMEOUT: 300 seconds (5 minutes)

PROCESS:
1. Create system prompt: "You are Sous-Chef AI assistant"
2. Include user context: "User has: rice, tomato, onion"
3. Send question to Ollama
4. Ollama processes and returns detailed response
5. Return response text
```

---

## 5. INDEX.HTML - FRONTEND

### Two-Panel Layout
```
LEFT PANEL              RIGHT PANEL
┌─────────────┐        ┌─────────────┐
│  Chef       │        │  Sous-Chef  │
│  Ingredien  │        │  AI (Chat)  │
│  ts         │   ↔    │             │
│             │        │ Click recipe│
│ Recipe List │        │ to see full │
│             │        │ details     │
└─────────────┘        └─────────────┘
  Quick Preview         Detailed Info
```

### Key JavaScript Functions

**generateRecipe()**
```javascript
// Called when user clicks "Generate Recipe" button
1. Get ingredients and filters from UI
2. Validate: Must have ingredients and at least one filter
3. Send POST to /api/ingredients
4. Handle response:
   - status='danger' → Show red alert 🚫 (dangerous items)
   - status='warning' → Show orange alert ⚠️ (dietary conflict)
   - status='success' → Show recipes ✅
5. Display recipe list in left panel
6. Each recipe clickable to get full details
```

**sendChat()**
```javascript
// Called when user sends message in chat
1. Get message text
2. Send POST to /api/chat with message
3. Handle response:
   - status='danger' → Show red safety alert 🚫
   - status='rejected' → Show rejection message
   - status='success' → Show response in chat
4. Append both user question and AI response to chat
5. Scroll down to show latest message
```

**handleRecipeClick(recipeName)**
```javascript
// Called when user clicks a recipe in left panel
1. Extract recipe name
2. Send message: "Tell me full details about [recipe name]"
3. Call sendChat() function
4. Response shows in right panel
```

---

## 6. HOW THE SYSTEM WORKS - COMPLETE FLOW

### Scenario: User makes Aloo Paratha with vegetarian diet

```
STEP 1: USER ACTION
└─ Clicks "Add" with ingredients: [chickpeas, wheat, tomato]
└─ Selects filter: [vegetarian]

STEP 2: FRONTEND SENDS REQUEST
└─ POST /api/ingredients
   {
     "ingredients": ["chickpeas", "wheat", "tomato"],
     "dietary_filters": ["vegetarian"]
   }

STEP 3: BACKEND PROCESSES (app.py)
└─ Receive request
└─ Call SafetyGuardrails.check_ingredient_safety()
   ├─ Check each ingredient against DANGEROUS_ITEMS
   ├─ "chickpeas" → Check whitelist → SAFE ✓
   ├─ "wheat" → Not dangerous → SAFE ✓
   ├─ "tomato" → Not dangerous → SAFE ✓
   └─ Result: safe=True, continue
   
├─ Call DietaryGuardrails.check_dietary_compatibility()
   ├─ Check "chickpeas" + "vegetarian"
   ├─ "chickpeas" whitelisted → Skip conflict check
   ├─ All ingredients → No conflicts
   └─ Result: compatible=True, continue
   
└─ Call ollama.suggest_recipe_names()
   ├─ Build prompt with ingredients and dietary filter
   ├─ Send to Ollama: "Suggest 3 vegetarian recipes with these ingredients"
   ├─ Ollama generates ideas:
   │  - Aloo Paratha (Potato-Stuffed Flatbread)
   │  - Chana Masala (Chickpea Curry)
   │  - Mixed Vegetable Paratha
   └─ Return formatted list

STEP 4: BACKEND RESPONDS
└─ HTTP 200 (always 200, never 500)
   {
     "status": "success",
     "recipes": [
       {"name": "Aloo Paratha", "time": "30 mins", "difficulty": "Easy", "dietary": "Vegetarian"},
       {"name": "Chana Masala", "time": "25 mins", "difficulty": "Medium", "dietary": "Vegetarian"}
     ]
   }

STEP 5: FRONTEND DISPLAYS
└─ Show recipes in left panel as clickable cards
└─ User clicks on "Aloo Paratha"

STEP 6: USER ASKS DETAILS
└─ Frontend sends chat message: "Tell me full details about Aloo Paratha"
└─ POST /api/chat
   {
     "message": "Tell me full details about Aloo Paratha"
   }

STEP 7: BACKEND PROCESSES CHAT
└─ Call SafetyGuardrails.check_recipe_safety()
   ├─ Check for dangerous items using word boundaries
   ├─ "rat" in "paratha"? NO (not a word boundary) ✓
   ├─ No dangerous items mentioned
   └─ Result: safe=True, continue
   
├─ Call ChatbotGuardrails.is_recipe_related()
   ├─ Count recipe keywords in message
   ├─ "Aloo" = ingredient, "Paratha" = dish
   ├─ "details" = keyword match
   └─ Result: is_recipe_related=True, continue
   
└─ Call ollama.get_recipe_details()
   ├─ Send detailed recipe request to Ollama
   ├─ Ollama generates full recipe with:
   │  - Ingredients with quantities
   │  - Step-by-step procedure
   │  - Nutrition info
   │  - Substitutes
   │  - Chef's tips
   └─ Return formatted response

STEP 8: DISPLAY FULL RECIPE
└─ Show in right panel (Sous-Chef AI)
└─ User reads complete recipe with instructions
```

---

## KEY CONCEPTS TO REMEMBER

### 1. Guardrails (Safety System)
**Three Checkpoints:**
1. **Safety Guardrails**: Block dangerous/spoiled ingredients
2. **Dietary Guardrails**: Warn about ingredient+filter conflicts
3. **Chatbot Guardrails**: Ensure questions are recipe-related

### 2. Exact Word Matching
**Prevents False Positives:**
- ❌ OLD: Substring matching ("rat" matches "pa**rat**ha")
- ✅ NEW: Word boundaries ("rat" only matches whole word)
- Result: "Aloo Paratha" works without safety false alarms!

### 3. Timeouts
**Why important:**
- Frontend: 300 seconds (5 minutes)
- Backend: 300 seconds (5 minutes)
- Ollama calls: Vary (90-300 seconds)
- All synchronized to prevent conflicts

### 4. Status Codes
**What each means:**
- `'success'`: Everything OK ✓
- `'warning'`: Dietary conflict detected ⚠️
- `'danger'`: Dangerous items detected 🚫
- `'rejected'`: Non-recipe question 🚫
- `'error'`: Server error ❌

---

## DEBUGGING TIPS

### Check Logs
```bash
# Terminal where flask is running shows:
[INFO] User ingredients: ['rice', 'chicken', 'tomato']
[GUARDRAIL] Dietary conflict detected!
[SAFETY] Unsafe items detected!
[OLLAMA] Processing recipe with Ollama...
```

### Common Issues & Solutions

**1. Chat timeout (5 minutes)**
- Ollama is slow → Wait more / restart Ollama
- Solution: Backend now waits up to 5 minutes

**2. False "dangerous item" alert on "Aloo Paratha"**
- "rat" was matching inside "paratha"
- Solution: Use word boundaries with regex

**3. "Chickpeas + Vegetarian = Conflict"**
- "chicken" in "chickpeas" was matching
- Solution: Use ingredient whitelist

**4. All errors showed as blank 500s**
- Errors not caught and returned as JSON
- Solution: Global error handlers return 200 with JSON

---

## FOR DEVELOPERS: FILE MODIFICATION GUIDE

### To Add a New Dietary Filter:
1. Open guardrails.py
2. Find DIETARY_CONFLICTS dictionary
3. Add new filter and conflicting ingredients
4. Example: `'kosher': ['pork', 'shellfish']`

### To Add New Dangerous Items:
1. Open guardrails.py
2. Find DANGEROUS_ITEMS dictionary
3. Add to appropriate category or create new one
4. Example: Add 'bleach' to 'poison' category

### To Block New Non-Recipe Questions:
1. Open guardrails.py
2. Find REJECT_PATTERNS in ChatbotGuardrails
3. Add keyword
4. Example: `'sports', 'movies'`

### To Change Timeouts:
1. Frontend: Open index.html → Search "300000"
2. Backend: Open app.py or ollama_service.py → Search "timeout="

---

END OF DOCUMENTATION
For questions, check the inline comments in each Python file!

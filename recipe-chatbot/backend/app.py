"""
CHEF INTELLIGENCE - BACKEND SERVER
===================================
Pure Ollama-powered recipe chatbot with comprehensive guardrails

ARCHITECTURE:
1. Flask REST API (port 5000) server that handles HTTP requests
2. Guardrails System (guardrails.py):
   - DietaryGuardrails: Detects ingredient/filter conflicts
   - ChatbotGuardrails: Ensures questions are recipe-related
   - SafetyGuardrails: Blocks dangerous/spoiled ingredients
3. Ollama Integration (ollama_service.py):
   - Connects to local Ollama instance (port 11434)
   - Calls AI models for recipe suggestions and detailed responses
4. Frontend Integration:
   - Serves static HTML/CSS/JS from ../frontend folder
   - CORS enabled for cross-origin requests

DATA FLOW:
User adds ingredients → /api/ingredients endpoint →
  Safety check → Dietary check → Ollama suggests recipes →
  Return recipe names and details

User asks chat question → /api/chat endpoint →
  Safety check → Recipe-related check → Ollama responds →
  Return detailed answer
"""

from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import logging
from guardrails import DietaryGuardrails, ChatbotGuardrails, SafetyGuardrails
from ollama_service import OllamaService
from pathlib import Path
import json

# =============================================================================
# INITIALIZATION SECTION
# =============================================================================

# Create Flask app with static frontend folder
app = Flask(__name__, static_folder='../frontend', static_url_path='')

# Enable CORS (Cross-Origin Resource Sharing) so frontend can call backend APIs
CORS(app)

# Setup logging - shows timestamps and log levels in console
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize services
logger.info("Initializing Chef Intelligence...")
ollama = OllamaService()  # Connect to local Ollama instance

# Check if Ollama is running and which models are available
ollama_status = ollama.check_connection()
logger.info(f"Ollama: {ollama_status['message']}")

# =============================================================================
# USER SESSION DATA (stored in memory while server is running)
# =============================================================================
# These store user's current session data
user_ingredients = set()  # e.g., {'rice', 'chicken', 'tomato'}
user_dietary_filters = set()  # e.g., {'vegetarian', 'gluten free'}
conversation_history = []  # e.g., [{'role': 'user', 'message': '...'}...]

# =============================================================================
# GLOBAL ERROR HANDLERS - Catch and return errors as JSON
# =============================================================================

@app.errorhandler(Exception)
def handle_error(error):
    """Catch ALL unhandled exceptions and return as JSON"""
    import traceback
    
    error_type = type(error).__name__
    error_msg = str(error)
    
    logger.error(f"[UNHANDLED ERROR] {error_type}: {error_msg}")
    logger.error(f"[TRACEBACK] {traceback.format_exc()}")
    
    try:
        return jsonify({
            'status': 'error',
            'message': f"Server error: {error_type} - {error_msg}",
            'type': error_type
        }), 200  # Return 200 so frontend gets error details
    except:
        # If JSON fails, return plain text
        return f'{{"status": "error", "message": "Critical server error"}}', 200, {'Content-Type': 'application/json'}


@app.errorhandler(500)
def handle_500(error):
    """Handle 500 errors explicitly"""
    logger.error(f"[500 ERROR] {error}")
    try:
        return jsonify({
            'status': 'error',
            'message': 'Internal server error'
        }), 200
    except:
        return '{"status": "error", "message": "Internal server error"}', 200, {'Content-Type': 'application/json'}


# ============================================================================
# ROUTES
# ============================================================================

@app.route('/api/status', methods=['GET'])
def status():
    """Get system status"""
    status_check = ollama.check_connection()
    
    return jsonify({
        'status': 'ok',
        'ollama_connected': status_check['connected'],
        'ollama_models': status_check['available_models'],
        'ingredients_stored': len(user_ingredients),
        'dietary_filters': list(user_dietary_filters),
        'message': status_check['message']
    })


@app.route('/api/ingredients', methods=['POST', 'OPTIONS'])
def add_ingredients():
    """
    ADD INGREDIENTS ENDPOINT
    ========================
    Purpose: Accept ingredients from user, check for conflicts, and suggest recipes
    
    PROCESS:
    1. Check if ingredients are SAFE (not spoiled/poison/dangerous)
    2. Check for DIETARY CONFLICTS (e.g., chicken + vegetarian)
    3. Call Ollama to suggest RECIPE NAMES (quick list for left panel)
    4. Return results to frontend
    
    Response statuses:
    - 'danger': Dangerous/spoiled ingredients detected → BLOCK recipe generation
    - 'warning': Dietary conflict detected → Show warning but suggest recipes
    - 'success': All good → Generate and return recipes
    - 'sweet': Detected sweet dish (sugar+milk) → Suggest sweet recipes only
    """
    
    # Handle CORS preflight requests
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        # STEP 1: Parse user request
        data = request.get_json()
        
        if not data or 'ingredients' not in data:
            return jsonify({
                'status': 'error',
                'message': 'No ingredients provided'
            }), 400
        
        ingredients = data.get('ingredients', [])  # List of ingredient names
        dietary_filters = data.get('dietary_filters', [])  # List of selected filters
        
        # Log for debugging
        logger.info(f"[RECIPE] User ingredients: {ingredients}")
        if dietary_filters:
            logger.info(f"[RECIPE] Dietary filters: {dietary_filters}")
        
        # ===== GUARDRAIL 0: SAFETY CHECK =====
        # Purpose: Block recipes if user tries to use spoiled/poison/dangerous items
        # Called BEFORE adding ingredients to session
        try:
            safety_check = SafetyGuardrails.check_ingredient_safety(ingredients)
            if not safety_check['safe']:
                # Dangerous items detected - BLOCK recipe generation
                logger.warning(f"[SAFETY] Dangerous ingredients detected!")
                logger.warning(f"[SAFETY] Unsafe items: {safety_check['unsafe_items']}")
                return jsonify({
                    'status': 'danger',  # Status = danger → Frontend shows red alert
                    'message': safety_check['warning'],
                    'unsafe_items': safety_check['unsafe_items'],
                    'recipes': []  # No recipes returned
                }), 200
        except Exception as safety_err:
            logger.warning(f"[WARNING] Safety check failed: {type(safety_err).__name__}: {safety_err}")
        
        # STEP 2: Add ingredients and filters to user session
        global user_ingredients, user_dietary_filters
        user_ingredients.update(ingredients)  # Add new ingredients to existing set
        user_dietary_filters.update(dietary_filters)  # Add new filters to existing set
        
        # ===== GUARDRAIL 1: DIETARY CONFLICT CHECK =====
        # Purpose: Warn user if their ingredients conflict with selected filters
        # Example: chicken + vegetarian filter = CONFLICT
        dietary_check = DietaryGuardrails.check_dietary_compatibility(
            list(user_ingredients),  # Current ingredients
            dietary_filters  # Selected dietary filters
        )
        
        if not dietary_check['compatible']:
            # Conflict found - show warning but still generate recipes
            logger.warning(f"[GUARDRAIL] Dietary conflict detected!")
            return jsonify({
                'status': 'warning',
                'message': dietary_check['warning'],
                'conflicts': dietary_check['conflicts'],
                'recipes': []
            }), 200
        
        # ===== Suggest RECIPE NAMES ONLY (not full recipes) =====
        logger.info("[OLLAMA] Requesting recipe names...")
        logger.info("[OLLAMA] ? Generating recipe suggestions...")
        
        recipe_result = ollama.suggest_recipe_names(
            list(user_ingredients),
            dietary_filters
        )
        
        if not recipe_result['success']:
            logger.error(f"[OLLAMA] Recipe suggestion failed: {recipe_result.get('error')}")
            return jsonify({
                'status': 'error',
                'message': recipe_result.get('error', 'Failed to suggest recipes'),
                'recipes': []
            }), 200
        
        logger.info(f"[OLLAMA] ? Suggested {len(recipe_result['recipes'])} recipes in {recipe_result['time_seconds']:.2f}s")
        
        # Transform recipe names to match frontend expectations
        # Convert backend format {name, time, difficulty, dietary} to frontend format {name, time_mins, difficulty, vegetarian}
        transformed_recipes = []
        for recipe in recipe_result['recipes']:
            transformed = {
                'name': recipe.get('name', 'Unknown Recipe'),
                'time_mins': int(''.join(filter(str.isdigit, str(recipe.get('time', '30')))) or '30'),
                'difficulty': recipe.get('difficulty', 'Medium'),
                'vegetarian': 'vegetarian' in str(recipe.get('dietary', '')).lower() or 'vegan' in str(recipe.get('dietary', '')).lower()
            }
            transformed_recipes.append(transformed)
        
        # Return recipe names + brief info ONLY
        return jsonify({
            'status': 'success',
            'message': f"Found {len(transformed_recipes)} recipes in {recipe_result['time_seconds']:.2f}s",
            'recipes': transformed_recipes,
            'suggestion_time': recipe_result['time_seconds'],
            'note': 'Click on a recipe name and ask in chat for full details!'
        }), 200
        
    except Exception as e:
        logger.error(f"[ERROR] /api/ingredients: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Server error: {str(e)}",
            'recipes': []
        }), 200


@app.route('/api/chat', methods=['POST', 'OPTIONS'])
def chat():
    """Chat about recipes with guardrails"""
    
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'status': 'error',
                'message': 'No message provided'
            }), 200
        
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'status': 'error',
                'message': 'Message cannot be empty'
            }), 200
        
        logger.info(f"[CHAT] User: {user_message}")
        
        # ===== GUARDRAIL 1: Check ingredient safety in chat request =====
        try:
            recipe_safety = SafetyGuardrails.check_recipe_safety(user_message)
            if not recipe_safety['safe']:
                logger.warning(f"[SAFETY] Unsafe recipe request detected!")
                return jsonify({
                    'status': 'danger',
                    'message': recipe_safety['warning'],
                    'unsafe_mentions': recipe_safety['unsafe_mentions']
                }), 200
        except Exception as safety_err:
            logger.warning(f"[WARNING] Recipe safety check failed: {safety_err}")
        
        # ===== GUARDRAIL 2: Check if question is recipe-related =====
        try:
            recipe_check = ChatbotGuardrails.is_recipe_related(user_message)
        except Exception as guard_err:
            logger.warning(f"[WARNING] Guardrail check failed, allowing message: {guard_err}")
            recipe_check = {'is_recipe_related': True}
        
        if not recipe_check.get('is_recipe_related', True):
            logger.info(f"[GUARDRAIL] Non-recipe question rejected")
            return jsonify({
                'status': 'rejected',
                'message': ChatbotGuardrails.get_rejection_message(),
                'reason': recipe_check.get('reason', 'Not recipe related'),
                'confidence': recipe_check.get('confidence', 0)
            }), 200
        
        # Store in conversation history
        try:
            conversation_history.append({
                'role': 'user',
                'message': user_message
            })
        except Exception as hist_err:
            logger.warning(f"[WARNING] Failed to store chat history: {hist_err}")
        
        # Build context from ingredients
        context = ""
        try:
            if user_ingredients:
                ingredients_list = [str(i) for i in list(user_ingredients)[:10]]
                context = f"User's available ingredients: {', '.join(ingredients_list)}"
        except Exception as context_error:
            logger.warning(f"[WARNING] Failed to build context: {context_error}")
            context = ""
        
        # ===== Get response from Ollama =====
        logger.info("[OLLAMA] Processing chat with Ollama...")
        logger.info("[OLLAMA] Be patient, the procedure will be given shortly...")
        
        try:
            chat_result = ollama.chat(user_message, context)
        except Exception as ollama_err:
            logger.error(f"[OLLAMA] Exception calling chat: {type(ollama_err).__name__}: {ollama_err}")
            return jsonify({
                'status': 'error',
                'message': f"Failed to process request: {str(ollama_err)[:100]}"
            }), 200
        
        if not chat_result or not isinstance(chat_result, dict):
            logger.error(f"[OLLAMA] Invalid response type: {type(chat_result)}")
            return jsonify({
                'status': 'error',
                'message': 'Invalid response from server'
            }), 200
        
        if not chat_result.get('success'):
            error_msg = chat_result.get('response', 'Unknown error')
            logger.error(f"[OLLAMA] Chat failed: {error_msg}")
            return jsonify({
                'status': 'error',
                'message': error_msg,
                'time': chat_result.get('time_seconds', 0)
            }), 200
        
        logger.info(f"[OLLAMA] Response generated in {chat_result.get('time_seconds', 0):.2f}s")
        
        # Store in history
        try:
            conversation_history.append({
                'role': 'assistant',
                'message': chat_result.get('response', '')
            })
        except Exception as hist_err2:
            logger.warning(f"[WARNING] Failed to store response in history: {hist_err2}")
        
        return jsonify({
            'status': 'success',
            'message': chat_result.get('response', ''),
            'time': chat_result.get('time_seconds', 0),
            'recipe_related': True
        }), 200
        
    except Exception as e:
        import traceback
        logger.error(f"[ERROR] /api/chat: {type(e).__name__}: {str(e)}")
        logger.error(f"[ERROR] Traceback: {traceback.format_exc()}")
        try:
            return jsonify({
                'status': 'error',
                'message': f"Server error: {type(e).__name__} - {str(e)}"
            }), 200
        except:
            return '{"status": "error", "message": "Server error"}', 200, {'Content-Type': 'application/json'}


@app.route('/api/ingredients', methods=['GET'])
def get_ingredients():
    """Get current user ingredients"""
    return jsonify({
        'status': 'ok',
        'ingredients': list(user_ingredients),
        'count': len(user_ingredients)
    })


@app.route('/api/clear', methods=['POST', 'OPTIONS'])
def clear_session():
    """Clear all user data and start fresh"""
    
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    global user_ingredients, user_dietary_filters, conversation_history
    
    user_ingredients.clear()
    user_dietary_filters.clear()
    conversation_history.clear()
    
    logger.info("[SESSION] Cleared all user data")
    
    return jsonify({
        'status': 'ok',
        'message': 'Session cleared. Ready to go!'
    })


@app.route('/api/dietary-filters', methods=['GET'])
def get_dietary_filters():
    """Get available dietary filter options"""
    return jsonify({
        'status': 'ok',
        'available_filters': [
            'vegetarian',
            'non-veg',
            'vegan',
            'gluten free',
            'nut free',
            'lactose free'
        ],
        'current_filters': list(user_dietary_filters)
    })


# ============================================================================
# STATIC FILE SERVING
# ============================================================================

@app.route('/favicon.ico')
def favicon():
    """Return a minimal favicon to prevent 404 errors"""
    return '', 204  # 204 No Content


@app.route('/')
def serve_index():
    """Serve the main frontend"""
    return send_file('../frontend/index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files from frontend folder"""
    try:
        return send_from_directory('../frontend', filename)
    except:
        # If file not found, serve index for SPA routing
        return send_file('../frontend/index.html')


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    logger.error(f"[ERROR] Unhandled server error: {str(error)}")
    return jsonify({'status': 'error', 'message': 'Internal server error'}), 200


# ============================================================================
# STARTUP
# ============================================================================

def print_startup_banner():
    """Print startup information"""
    print("\n" + "="*80)
    print("[CHEF INTELLIGENCE - OLLAMA-POWERED RECIPE ASSISTANT]".center(80))
    print("="*80)
    print("\n[OK] Flask backend ready at http://localhost:5000")
    print(f"[OK] Ollama: {ollama_status['message']}")
    
    if ollama_status['available_models']:
        print(f"[OK] Available Models: {', '.join(ollama_status['available_models'])}")
    else:
        print("[WARN] No Ollama models found. Pull one with: ollama pull mistral")
    
    print("\n[ENDPOINTS:]")
    print("  POST /api/ingredients       - Add ingredients & generate recipe")
    print("  GET  /api/ingredients       - Get current ingredients")
    print("  POST /api/chat              - Chat with Sous-Chef AI")
    print("  GET  /api/dietary-filters   - Get dietary filter options")
    print("  POST /api/clear             - Reset session")
    print("  GET  /api/status            - Get system status")
    
    print("\n[GUARDRAILS ACTIVE:]")
    print("  [*] Dietary compatibility checking")
    print("  [*] Recipe-only chatbot responses")
    print("  [*] Ingredient conflict detection")
    
    print("\n[PERFORMANCE:]")
    print("  * Recipe names: 5-15 seconds (quick preview)")
    print("  * Full recipes: 20-40 seconds (via chat)")
    print("  * Chat responses: 5-15 seconds")
    
    print("="*80 + "\n")


if __name__ == '__main__':
    print_startup_banner()
    
    if not ollama_status['connected']:
        print("[WARN] WARNING: Ollama is not connected!")
        print("\nPlease ensure Ollama is running:")
        print("  1. Download from https://ollama.ai")
        print("  2. Run: ollama serve")
        print("  3. Pull a model: ollama pull mistral")
        print("\nStarting Flask anyway. Will attempt to connect when requests come in.\n")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        use_reloader=False
    )



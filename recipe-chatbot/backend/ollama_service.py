"""
Ollama Service - Local LLM Integration
Handles recipe generation and cooking assistance using Ollama
"""

import requests
import json
import time
import re
from typing import Optional, Dict, List

class OllamaService:
    """Interface to Ollama for recipe suggestions and cooking guidance"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "mistral"):
        self.base_url = base_url
        self.model = model
        self.generate_endpoint = f"{base_url}/api/generate"
        self.chat_endpoint = f"{base_url}/api/chat"
        self.models_endpoint = f"{base_url}/api/tags"
    
    def check_connection(self) -> Dict:
        """Check if Ollama is running and accessible"""
        try:
            response = requests.get(
                self.models_endpoint,
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                models = data.get('models', [])
                available_models = [m.get('name', '') for m in models]
                
                return {
                    'connected': True,
                    'available_models': available_models,
                    'message': f"Ollama connected with {len(available_models)} model(s)"
                }
        except Exception as e:
            return {
                'connected': False,
                'available_models': [],
                'message': f"Ollama not available: {str(e)}"
            }
    
    def suggest_recipe_names(self, ingredients: List[str], dietary_filters: List[str] = None) -> Dict:
        """
        Suggest recipe NAMES ONLY with basic info (difficulty, time, dietary)
        Quick response for left panel
        
        Args:
            ingredients: List of available ingredients
            dietary_filters: List of dietary restrictions
            
        Returns:
            {
                'success': bool,
                'recipes': list of {'name', 'difficulty', 'time', 'dietary'},
                'time_seconds': float
            }
        """
        try:
            start_time = time.time()
            
            # Ensure ingredients is a list
            if not isinstance(ingredients, list):
                ingredients = [str(ingredients)]
            
            # Ensure dietary_filters is a list or empty
            if dietary_filters is None:
                dietary_filters = []
            elif not isinstance(dietary_filters, list):
                dietary_filters = [str(dietary_filters)]
            
            dietary_str = ""
            dietary_constraint = ""
            if dietary_filters:
                dietary_str = f"\nDietary preferences: {', '.join(str(d) for d in dietary_filters)}"
                dietary_filters_lower = [d.lower() for d in dietary_filters]
                
                # Build strict constraint based on dietary filters
                if 'vegetarian' in dietary_filters_lower:
                    dietary_constraint = "\n**IMPORTANT: The user is VEGETARIAN. DO NOT suggest any recipes with chicken, meat, fish, seafood, eggs, or non-vegetarian ingredients.\nPrioritize recipes with legumes like chickpeas (chana), rajmas, lentils, and paneer as protein sources.**"
                elif 'vegan' in dietary_filters_lower:
                    dietary_constraint = "\n**IMPORTANT: The user is VEGAN. DO NOT suggest any recipes with chicken, meat, fish, seafood, eggs, dairy, milk, yogurt, or any animal products.**"
                elif 'non-veg' in dietary_filters_lower:
                    dietary_constraint = "\n**IMPORTANT: The user prefers non-vegetarian recipes. You can use chicken, meat, fish, and seafood.**"
            
            ingredients_str = ', '.join(str(i) for i in ingredients)
            
            # Detect dish type from ingredients
            ingredients_lower = [i.lower() for i in ingredients]
            dish_type_hint = ""
            
            # Check if this is a sweet dish
            sweet_indicators = ['sugar', 'jaggery', 'honey', 'milk', 'condensed milk', 'cream', 'dessert']
            savory_indicators = ['salt', 'chili', 'pepper', 'cumin', 'turmeric', 'ginger', 'garlic', 'onion', 'tomato']
            
            sweet_count = sum(1 for ing in ingredients_lower for sweet in sweet_indicators if sweet in ing)
            savory_count = sum(1 for ing in ingredients_lower for savory in savory_indicators if savory in ing)
            
            if sweet_count >= 2 and savory_count == 0:
                dish_type_hint = "\n**IMPORTANT: The user has primarily sweet ingredients (sugar, milk, etc.). Suggest SWEET RECIPES ONLY (desserts, puddings, beverages) - NOT savory dishes.**"
            elif sweet_count >= 1 and savory_count >= 1:
                dish_type_hint = "\n**NOTE: User has both sweet and savory ingredients. Mix both sweet and savory recipes or fusion recipes.**"
            
            prompt = f"""You are an expert Indian chef. A user has these ingredients:
{ingredients_str}{dietary_str}{dietary_constraint}{dish_type_hint}

Suggest 3 Indian recipes they can make. For EACH recipe, format as: RECIPE: [Name] | TIME: [minutes] mins | DIFFICULTY: [Easy/Medium/Hard] | DIETARY: [Vegetarian/Non-Veg/Vegan]

Important Rules:
1. Each recipe MUST be on ONE line only
2. Use the exact format shown above
3. STRICTLY follow the dietary preferences
4. Only use ingredients the user has available
5. Match the dish type (sweet/savory) based on their ingredients
6. Never suggest recipes that violate their dietary preference
7. For vegetarian/vegan diets, prioritize chickpeas (chana), rajmas, lentils, beans, paneer, and tofu as protein sources

Example format:
RECIPE: Aloo Gobi | TIME: 25 mins | DIFFICULTY: Easy | DIETARY: Vegetarian
RECIPE: Dal Tadka | TIME: 35 mins | DIFFICULTY: Medium | DIETARY: Vegetarian
RECIPE: Tomato Rice | TIME: 20 mins | DIFFICULTY: Easy | DIETARY: Vegetarian

Now suggest 3 recipes the user can make with their ingredients and dietary preferences."""

            response = requests.post(
                self.generate_endpoint,
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False,
                    'temperature': 0.6,
                    'top_p': 0.8
                },
                timeout=90
            )
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                response_text = response.json().get('response', '')
                recipes = self._parse_recipe_names(response_text)
                
                return {
                    'success': True,
                    'recipes': recipes,
                    'time_seconds': elapsed,
                }
            else:
                return {
                    'success': False,
                    'recipes': [],
                    'time_seconds': elapsed,
                    'error': f"Ollama error: {response.status_code}"
                }
                
        except requests.Timeout:
            return {
                'success': False,
                'recipes': [],
                'time_seconds': time.time() - start_time,
                'error': "Timeout - please try again"
            }
        except Exception as e:
            return {
                'success': False,
                'recipes': [],
                'time_seconds': 0,
                'error': str(e)
            }
    
    def _parse_recipe_names(self, response_text: str) -> List[Dict]:
        """Parse recipe names from Ollama response"""
        import re
        recipes = []
        lines = response_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or 'RECIPE:' not in line:
                continue
            
            try:
                # Parse format: RECIPE: Name | TIME: 30 mins | DIFFICULTY: Easy | DIETARY: Vegetarian
                if '|' in line:
                    parts = line.split('|')
                    recipe_data = {}
                    
                    for part in parts:
                        part = part.strip()
                        if 'RECIPE:' in part:
                            recipe_data['name'] = part.replace('RECIPE:', '').strip()
                        elif 'TIME:' in part:
                            time_str = part.replace('TIME:', '').strip()
                            recipe_data['time'] = time_str  # Keep as string for app.py to parse
                        elif 'DIFFICULTY:' in part:
                            recipe_data['difficulty'] = part.replace('DIFFICULTY:', '').strip()
                        elif 'DIETARY:' in part:
                            recipe_data['dietary'] = part.replace('DIETARY:', '').strip()
                    
                    # Only add if we have at least name
                    if 'name' in recipe_data and recipe_data['name']:
                        recipe_data.setdefault('time', '30')
                        recipe_data.setdefault('difficulty', 'Medium')
                        recipe_data.setdefault('dietary', 'Vegetarian')
                        recipes.append(recipe_data)
                else:
                    # Fallback: try to extract just the recipe name
                    name = line.replace('RECIPE:', '').strip()
                    # Remove numbering if present (1., 2., etc.)
                    name = re.sub(r'^[\d]+\.\s*', '', name).strip()
                    if name and len(name) > 2:
                        recipes.append({
                            'name': name,
                            'time': '30',
                            'difficulty': 'Medium',
                            'dietary': 'Vegetarian'
                        })
            
            except Exception as e:
                print(f"Error parsing recipe line: {line} - {e}")
                continue
        
        return recipes[:3]  # Return max 3
    
    def get_recipe_details(self, recipe_name: str, ingredients: List[str] = None) -> Dict:
        """
        Get FULL recipe details from Ollama (called from chat)
        Includes steps, nutrients, substitutes, enhanced title
        
        Args:
            recipe_name: Name of the recipe
            ingredients: User's available ingredients (for context)
            
        Returns:
            {
                'success': bool,
                'full_recipe': str (complete with everything),
                'time_seconds': float
            }
        """
        try:
            start_time = time.time()
            
            context = ""
            if ingredients:
                context = f"\nUser has: {', '.join(ingredients)}"
            
            prompt = f"""You are an expert Indian chef. Provide COMPLETE details for making: {recipe_name}

{context}

Format your response with these sections:

RECIPE TITLE: [Enhanced name with style/origin]

COOKING TIME: [estimated time]
DIFFICULTY: Easy/Medium/Hard
SERVES: [number]

INGREDIENTS NEEDED:
- [ingredient with quantity]
- [ingredient with quantity]
...

STEP-BY-STEP PROCEDURE:
1. [Clear step]
2. [Clear step]
...

NUTRITIONAL INFO:
- Calories per serving: [number]
- Protein: [grams]
- Carbs: [grams]
- Fat: [grams]

INGREDIENT SUBSTITUTES:
- [Original ingredient] → [Alternative 1], [Alternative 2]
- For legume-based dishes: chickpeas (chana) and rajmas are excellent protein sources and can be substituted with other lentils
- [Original ingredient] → [Alternative]

CHEF'S TIPS:
- [Tip 1]
- [Tip 2]
- [Tip 3]

Be detailed and practical. Make it restaurant-quality.
Note: Chickpeas (chana) and rajmas are nutritious vegetarian proteins rich in fiber and minerals."""

            response = requests.post(
                self.generate_endpoint,
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False,
                    'temperature': 0.8,
                    'top_p': 0.9
                },
                timeout=120
            )
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                recipe_detail = response.json().get('response', '')
                
                return {
                    'success': True,
                    'full_recipe': recipe_detail,
                    'time_seconds': elapsed,
                }
            else:
                return {
                    'success': False,
                    'full_recipe': '',
                    'time_seconds': elapsed,
                    'error': f"Error: {response.status_code}"
                }
                
        except requests.Timeout:
            return {
                'success': False,
                'full_recipe': '',
                'time_seconds': time.time() - start_time,
                'error': "Request timed out"
            }
        except Exception as e:
            return {
                'success': False,
                'full_recipe': '',
                'time_seconds': 0,
                'error': str(e)
            }
    
    def suggest_recipe(self, ingredients: List[str], dietary_filters: List[str] = None) -> Dict:
        """
        DEPRECATED: Use suggest_recipe_names() instead for quick suggestions
        Kept for backwards compatibility
        """
        return self.suggest_recipe_names(ingredients, dietary_filters)
    
    def chat(self, question: str, context: str = "") -> Dict:
        """
        Chat with Ollama about recipes
        
        Args:
            question: User's question
            context: Previous conversation context
            
        Returns:
            {
                'success': bool,
                'response': str,
                'time_seconds': float
            }
        """
        start_time = time.time()
        try:
            system_prompt = f"""You are a friendly and knowledgeable Indian chef assistant named 'Sous-Chef AI'. 
Your role is to help users cook delicious Indian recipes. You provide:
- Recipe suggestions
- Cooking instructions
- Ingredient tips and alternatives
- Dietary advice for recipes

Always be helpful, practical, and enthusiastic about cooking!
{f"Context: {context}" if context else ""}"""  

            print(f"[DEBUG] Sending chat request to {self.chat_endpoint}")
            print(f"[DEBUG] Using model: {self.model}")
            print(f"[DEBUG] Question: {question}")
            
            response = requests.post(
                self.chat_endpoint,
                json={
                    'model': self.model,
                    'messages': [
                        {'role': 'system', 'content': system_prompt},
                        {'role': 'user', 'content': question}
                    ],
                    'stream': False,
                    'temperature': 0.7
                },
                timeout=300
            )
            
            elapsed = time.time() - start_time
            print(f"[DEBUG] Response status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    response_data = response.json()
                    print(f"[DEBUG] Response data keys: {response_data.keys()}")
                    
                    # Try to extract message content
                    chat_response = ""
                    if 'message' in response_data:
                        if isinstance(response_data['message'], dict):
                            chat_response = response_data['message'].get('content', '')
                        else:
                            chat_response = str(response_data['message'])
                    elif 'response' in response_data:
                        chat_response = response_data['response']
                    else:
                        chat_response = "No response content found"
                    
                    if not chat_response:
                        print(f"[DEBUG] Empty response content, full data: {response_data}")
                    
                    return {
                        'success': True,
                        'response': chat_response,
                        'time_seconds': elapsed
                    }
                except Exception as parse_error:
                    print(f"[DEBUG] Error parsing response: {parse_error}")
                    print(f"[DEBUG] Raw response text: {response.text[:500]}")
                    return {
                        'success': False,
                        'response': f"Error parsing Ollama response: {str(parse_error)}",
                        'time_seconds': elapsed
                    }
            else:
                error_msg = f"Ollama returned status {response.status_code}"
                try:
                    error_data = response.json()
                    error_msg += f": {error_data}"
                except:
                    error_msg += f": {response.text[:200]}"
                print(f"[DEBUG] {error_msg}")
                return {
                    'success': False,
                    'response': error_msg,
                    'time_seconds': elapsed
                }
                
        except requests.Timeout:
            elapsed = time.time() - start_time
            print(f"[DEBUG] Request to Ollama timed out after {elapsed}s")
            return {
                'success': False,
                'response': "Response is taking a while... (Ollama is processing in the background)",
                'time_seconds': elapsed
            }
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"[DEBUG] Exception in chat method: {type(e).__name__}: {str(e)}")
            import traceback
            print(f"[DEBUG] Traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'response': f"Error: {type(e).__name__} - {str(e)}",
                'time_seconds': elapsed
            }


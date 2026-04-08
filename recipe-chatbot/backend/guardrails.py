"""
GUARDRAILS SYSTEM
=================
This file contains all validation and safety logic for the recipe chatbot:
1. DietaryGuardrails - Detects conflicts between ingredients and dietary filters
2. ChatbotGuardrails - Ensures questions are recipe-related
3. SafetyGuardrails - Prevents use of dangerous/spoiled/unsafe ingredients
"""

class DietaryGuardrails:
    """
    DIETARY GUARDRAILS CLASS
    =======================
    Purpose: Prevents incompatible ingredient + filter combinations
    Example: User selects "vegetarian" but adds "chicken" → CONFLICT DETECTED ⚠️
    """
    
    # DIETARY_CONFLICTS: Maps each dietary filter to ingredients that conflict with it
    # Key: dietary filter (e.g., 'vegetarian')
    # Value: list of conflicting ingredients that user should NOT use
    DIETARY_CONFLICTS = {
        'vegetarian': ['chicken', 'egg', 'eggs', 'meat', 'beef', 'pork', 'fish', 'seafood', 'mutton', 'lamb', 'non-veg'],
        'non-veg': ['vegetarian', 'vegan'],
        'vegan': ['chicken', 'egg', 'eggs', 'meat', 'beef', 'pork', 'fish', 'seafood', 'mutton', 'lamb', 'milk', 'yogurt', 'cream', 'cheese', 'paneer', 'ghee', 'butter', 'non-veg'],
        'gluten free': ['flour', 'wheat', 'bread', 'pasta', 'noodles', 'barley'],
        'nut free': ['nuts', 'peanuts', 'almonds', 'cashew', 'cashews', 'walnut', 'walnuts', 'pine nuts', 'hazelnut', 'hazelnuts', 'pecan', 'pecans', 'pistachio', 'pistachios'],
        'lactose free': ['milk', 'yogurt', 'cream', 'cheese', 'paneer', 'butter', 'ghee'],
    }
    
    # INGREDIENT_WHITELIST: Safe ingredients that contain conflicting keywords but are NOT actually dangerous
    # Example: "chickpeas" contains "chicken" but chickpeas ARE vegetarian!
    # Purpose: Skip safety check for these whitelisted items to avoid false positives
    INGREDIENT_WHITELIST = [
        'chickpeas', 'chana', 'chicken pea', 'garlic', 'ginger', 'garlic powder',
        'eggplant', 'egg noodles', 'egg fried rice'
    ]
    
    @staticmethod
    def check_dietary_compatibility(ingredients: list, dietary_filters: list) -> dict:
        """
        CHECK DIETARY COMPATIBILITY
        ===========================
        Purpose: Scan ingredients against selected dietary filters to find conflicts
        
        How it works:
        1. Convert all inputs to lowercase for case-insensitive matching
        2. For each selected dietary filter (e.g., "vegetarian"):
           - Get the list of incompatible ingredients
           - Check if any user ingredients match the incompatible list
           - If match found → Add to conflicts list
        3. Return success (compatible=True) or failure with conflict details
        
        Args:
            ingredients: List of ingredients user has added (e.g., ['rice', 'chicken', 'tomato'])
            dietary_filters: List of dietary filters selected (e.g., ['vegetarian', 'gluten free'])
            
        Returns:
            {
                'compatible': True/False,
                'conflicts': list of found conflicts,
                'warning': warning message for user
            }
        """
        conflicts = []
        
        # STEP 1: Normalize all inputs to lowercase for consistent matching
        ingredients_lower = [ing.lower() for ing in ingredients]
        dietary_lower = [d.lower() for d in dietary_filters]
        
        # STEP 2: Check each dietary filter for conflicts
        for diet_filter in dietary_lower:
            # Check if this filter is in our conflict dictionary
            if diet_filter in DietaryGuardrails.DIETARY_CONFLICTS:
                conflicting_ingredients = DietaryGuardrails.DIETARY_CONFLICTS[diet_filter]
                
                # Check each user ingredient against this filter's conflict list
                for ingredient in ingredients_lower:
                    # IMPORTANT: Skip whitelisted ingredients (they're safe despite containing keywords)
                    if ingredient in DietaryGuardrails.INGREDIENT_WHITELIST:
                        continue
                    
                    # WORD-BOUNDARY MATCHING: Only match complete words, not substrings
                    # This prevents "chicken" from matching "chickpeas"
                    ingredient_words = ingredient.split()  # Split into individual words
                    has_conflict = False
                    
                    # Check each word in the ingredient
                    for word in ingredient_words:
                        # Clean punctuation from word
                        word_clean = word.lower().strip('.,;:')
                        # Check if this word exactly matches any conflicting ingredient
                        if word_clean in conflicting_ingredients:
                            has_conflict = True
                            break
                    
                    # If conflict found, add to conflicts list
                    if has_conflict:
                        conflicts.append({
                            'ingredient': ingredient,
                            'dietary_filter': diet_filter,
                            'conflict': f"'{ingredient}' conflicts with {diet_filter} diet"
                        })
        
        # STEP 3: Return result
        if conflicts:
            # If conflicts found, create warning message
            warning_msg = "⚠️ Dietary Conflict Detected!\n"
            for conflict in conflicts:
                warning_msg += f"  • {conflict['conflict']}\n"
            warning_msg += "\nRecipes may not match your dietary preferences."
            
            return {
                'compatible': False,
                'conflicts': conflicts,
                'warning': warning_msg
            }
        
        # No conflicts found - all ingredients compatible with selected filters ✅
        return {
            'compatible': True,
            'conflicts': [],
            'warning': None
        }


class ChatbotGuardrails:
    """
    CHATBOT GUARDRAILS CLASS
    ========================
    Purpose: Ensure Sous-Chef AI only answers recipe-related questions
    Strategy: Check user question against recipe keywords and reject patterns
    """
    
    # RECIPE_KEYWORDS: Words that indicate a question is about recipes
    # Used to ALLOW questions that contain these keywords
    # Examples: "recipe", "cook", "ingredients", "how to make", "instructions"
    RECIPE_KEYWORDS = [
        'recipe', 'cook', 'prepare', 'make', 'ingredient', 'dish',
        'how to', 'instructions', 'steps', 'procedure', 'method',
        'cooking', 'cuisine', 'food', 'meal', 'diet', 'dietary',
        'allergy', 'vegetarian', 'vegan', 'spice', 'flavor', 'taste',
        'substitute', 'alternative', 'replace', 'combination', 'pair',
        'serve', 'side dish', 'garnish', 'topping', 'seasoning',
        'kitchen', 'oven', 'stove', 'pan', 'pot', 'utensil',
        'bake', 'fry', 'boil', 'steam', 'grill', 'toast', 'sauté',
        'blend', 'chop', 'mince', 'dice', 'slice', 'cube'
    ]
    
    # REJECT_PATTERNS: Words that indicate a question is NOT about recipes
    # Used to REJECT questions that contain these keywords
    # Examples: "weather", "politics", "movies", "stocks", "medical"
    REJECT_PATTERNS = [
        'weather', 'news', 'politics', 'sports', 'movie', 'music',
        'math', 'history', 'science', 'travel', 'love', 'dating',
        'money', 'finance', 'stock', 'crypto', 'medical', 'disease',
        'covid', 'vaccine', 'diagnosis', 'prescription', 'doctor'
    ]
    
    @staticmethod
    def is_recipe_related(question: str) -> dict:
        """
        IS RECIPE RELATED?
        =================
        Purpose: Determine if a user question is about recipes or something else
        
        How it works:
        1. Convert question to lowercase
        2. Check if question contains any REJECT_PATTERNS → Reject immediately
        3. Count how many RECIPE_KEYWORDS appear in question
        4. Calculate confidence score (0-1)
        5. Return result with confidence level
        
        Args:
            question: User's question text
            
        Returns:
            {
                'is_recipe_related': True/False,
                'confidence': score from 0.0 to 1.0,
                'reason': explanation for the decision
            }
        """
        question_lower = question.lower()
        
        # STEP 1: Check for rejection patterns first (high confidence rejection)
        for pattern in ChatbotGuardrails.REJECT_PATTERNS:
            if pattern in question_lower:
                return {
                    'is_recipe_related': False,
                    'confidence': 1.0,
                    'reason': f"Question appears to be about '{pattern}', not recipes"
                }
        
        # STEP 2: Count recipe keyword matches
        keyword_count = 0
        for keyword in ChatbotGuardrails.RECIPE_KEYWORDS:
            if keyword in question_lower:
                keyword_count += 1
        
        # STEP 3: Calculate confidence score
        max_possible = len(ChatbotGuardrails.RECIPE_KEYWORDS)
        confidence = keyword_count / max_possible if max_possible > 0 else 0
        
        # STEP 4: Decision - accept if confidence > 5% or at least 1 keyword matches
        is_recipe = confidence > 0.05 or keyword_count > 0
        
        # Create explanation message
        reason = "Recipe-related question detected" if is_recipe else "Question does not appear to be recipe-related"
        
        return {
            'is_recipe_related': is_recipe,
            'confidence': min(confidence, 1.0),
            'reason': reason
        }
    
    @staticmethod
    def get_rejection_message() -> str:
        """
        GET REJECTION MESSAGE
        ====================
        Returns a polite message when user asks non-recipe questions
        Tells user what kinds of questions Sous-Chef AI can help with
        """
        return (
            "🍳 I'm Chef Intelligence, your recipe assistant! I can only help with:\n"
            "• Recipe suggestions based on your ingredients\n"
            "• Cooking instructions and methods\n"
            "• Ingredient substitutions\n"
            "• Dietary filtering and preferences\n"
            "• Food combinations and pairings\n\n"
            "Please ask me something about recipes or cooking!"
        )


class SafetyGuardrails:
    """
    SAFETY GUARDRAILS CLASS
    =======================
    Purpose: Prevent use of dangerous, spoiled, or unsafe ingredients
    Triggers: Blocks recipes when user tries to use poison, spoiled items, dangerous animals, etc.
    """
    
    # DANGEROUS_ITEMS: Dictionary of unsafe items organized by danger category
    # Each category contains a list of items that should NEVER be used for cooking
    # Used to prevent recipes with: poison, spoiled food, dangerous animals, unsafe plants, etc.
    DANGEROUS_ITEMS = {
        # SPOILED: Food items that are rotten/expired/bad
        'spoiled': ['rotten', 'spoiled', 'expired', 'moldy', 'mold', 'decayed', 'decomposed', 'bad', 'off', 'sour milk'],
        
        # POISON: Toxic substances and harmful chemicals
        'poison': ['poison', 'toxic', 'cyanide', 'arsenic', 'strychnine', 'pesticide', 'insecticide', 'rat poison', 'bleach', 'ammonia', 'acid'],
        
        # DANGEROUS_ANIMALS: Animals not suitable for food
        'dangerous_animals': ['snake', 'viper', 'cobra', 'python', 'crocodile', 'eagle', 'vulture', 'owl', 'bat', 'rat', 'mouse', 'insect', 'bug', 'worm', 'saliva'],
        
        # UNSAFE_PLANTS: Plants/seeds that are poisonous
        'unsafe_plants': ['nightshade', 'hemlock', 'castor', 'ricin', 'cassava root', 'raw kidney bean', 'kidney bean'],
        
        # HUMAN_ITEMS: Human body parts (obviously cannot be used for cooking)
        'human_items': ['human', 'flesh', 'blood', 'organ'],
        
        # NON_EDIBLE: Non-food items that cannot be eaten
        'non_edible': ['plastic', 'glass', 'metal', 'stone', 'dirt', 'soil', 'sand', 'paper', 'wood', 'fabric', 'leather'],
    }
    
    @staticmethod
    def check_ingredient_safety(ingredients: list) -> dict:
        """
        CHECK INGREDIENT SAFETY
        =======================
        Purpose: Scan each ingredient for dangerous/spoiled items BEFORE recipe generation
        This is the first safety checkpoint when user adds ingredients
        
        How it works:
        1. For each ingredient added by user:
           - Check if it contains any items from DANGEROUS_ITEMS
           - Use exact word matching to avoid false positives
           - Collect all unsafe items found
        2. If any unsafe items detected:
           - Create detailed warning message
           - Return safe=False so recipe generation is blocked
        3. Return result
        
        Args:
            ingredients: List of ingredients user has added
            
        Returns:
            {
                'safe': True/False,
                'unsafe_items': list of dangerous items detected,
                'warning': message explaining what's dangerous
            }
        """
        unsafe_items = []
        # Keep track of already-found dangers to avoid duplicate reporting
        found_dangers = set()
        
        # STEP 1: Normalize ingredients to lowercase
        ingredients_lower = [str(ing).lower() for ing in ingredients]
        
        # STEP 2: Check each ingredient against dangerous items database
        for ingredient in ingredients_lower:
            
            # Check each danger category (spoiled, poison, animals, etc.)
            for danger_category, danger_list in SafetyGuardrails.DANGEROUS_ITEMS.items():
                # Check each dangerous item in this category
                for danger_phrase in danger_list:
                    danger_phrase_lower = str(danger_phrase).lower().strip()
                    
                    # MULTI-WORD PHRASES: Check for exact phrase match
                    # Examples: "sour milk", "rat poison", "raw kidney bean"
                    if ' ' in danger_phrase_lower:
                        # Only match if full phrase is present in ingredient
                        if danger_phrase_lower in ingredient:
                            # Avoid duplicate reporting of same danger
                            danger_key = f"{ingredient}_{danger_category}"
                            if danger_key not in found_dangers:
                                unsafe_items.append({
                                    'ingredient': ingredient,
                                    'category': danger_category,
                                    'item': danger_phrase,
                                    'reason': f"Contains unsafe item: {danger_phrase} ({danger_category})"
                                })
                                found_dangers.add(danger_key)
                                break  # Found match in this category, move to next
                    else:
                        # SINGLE-WORD ITEMS: Check for exact word match only
                        # Examples: "poison", "snake", "plastic"
                        # This prevents "rat" from matching "paratha"
                        ingredient_words = ingredient.split()
                        for word in ingredient_words:
                            # Clean punctuation from word for comparison
                            word_clean = word.lower().strip('.,;:-')
                            # Only exact word match (not substring)
                            if word_clean == danger_phrase_lower:
                                # Avoid duplicate reporting
                                danger_key = f"{ingredient}_{danger_category}"
                                if danger_key not in found_dangers:
                                    unsafe_items.append({
                                        'ingredient': ingredient,
                                        'category': danger_category,
                                        'item': danger_phrase,
                                        'reason': f"Contains unsafe item: {danger_phrase} ({danger_category})"
                                    })
                                    found_dangers.add(danger_key)
                                break
        
        # STEP 3: Return result
        if unsafe_items:
            # Unsafe items found - create warning
            warning_msg = "🚫 SAFETY ALERT - DANGEROUS INGREDIENTS DETECTED!\n\n"
            for item in unsafe_items:
                warning_msg += f"  ❌ {item['ingredient']} - {item['reason']}\n"
            warning_msg += "\nThese ingredients cannot be used for cooking. Please use safe, edible ingredients only."
            
            return {
                'safe': False,
                'unsafe_items': unsafe_items,
                'warning': warning_msg
            }
        
        # No unsafe items found ✅
        return {
            'safe': True,
            'unsafe_items': [],
            'warning': None
        }
    
    @staticmethod
    def check_recipe_safety(question: str) -> dict:
        """
        CHECK RECIPE SAFETY
        ===================
        Purpose: Scan chat questions for mentions of dangerous items BEFORE Ollama responds
        This is the second safety checkpoint when user asks about recipes
        
        How it works:
        1. Scan user's question for any dangerous item mentions
        2. Use word boundary detection to match whole words only
           - Multi-word phrases: exact substring match
           - Single words: \b word boundaries to prevent substring matching
        3. If dangerous items mentioned:
           - Block the request with warning
           - Return safe=False to prevent Ollama response
        4. Return result
        
        Args:
            question: User's recipe question/request
            
        Returns:
            {
                'safe': True/False,
                'unsafe_mentions': list of dangerous items mentioned,
                'warning': message explaining what's dangerous
            }
        """
        import re
        
        question_lower = str(question).lower()
        unsafe_mentions = []
        
        # STEP 1: Check for any dangerous items mentioned in the question
        for danger_category, danger_list in SafetyGuardrails.DANGEROUS_ITEMS.items():
            # Check each dangerous item
            for danger_word in danger_list:
                danger_word_lower = str(danger_word).lower()
                
                # MULTI-WORD PHRASES: Use exact substring matching
                # Examples: "sour milk", "rat poison" in a sentence
                if ' ' in danger_word_lower:
                    # Just check if full phrase is present
                    if danger_word_lower in question_lower:
                        unsafe_mentions.append({
                            'item': danger_word,
                            'category': danger_category
                        })
                else:
                    # SINGLE-WORD ITEMS: Use word boundaries \b to match complete words only
                    # This prevents "rat" from matching inside "paratha"
                    # Example: \brat\b matches "rat meat" but NOT "paratha"
                    pattern = r'\b' + re.escape(danger_word_lower) + r'\b'
                    if re.search(pattern, question_lower):
                        unsafe_mentions.append({
                            'item': danger_word,
                            'category': danger_category
                        })
        
        # STEP 2: Return result
        if unsafe_mentions:
            # Dangerous items mentioned - create warning
            warning_msg = "🚫 SAFETY ALERT - UNSAFE REQUEST DETECTED!\n\n"
            warning_msg += "Your request mentions ingredients or items that cannot be used for cooking:\n"
            for mention in unsafe_mentions:
                warning_msg += f"  ❌ {mention['item']} ({mention['category']})\n"
            warning_msg += "\nI can only help with recipes using safe, edible ingredients. Please refine your request!"
            
            return {
                'safe': False,
                'unsafe_mentions': unsafe_mentions,
                'warning': warning_msg
            }
        
        # No dangerous items mentioned - question is safe ✅
        return {
            'safe': True,
            'unsafe_mentions': [],
            'warning': None
        }


if __name__ == "__main__":
    # Test guardrails
    print("=" * 80)
    print("TESTING GUARDRAILS")
    print("=" * 80)
    
    # Test 1: Dietary conflict
    print("\n[TEST 1] Dietary Conflict Detection")
    result = DietaryGuardrails.check_dietary_compatibility(
        ['chicken', 'oil', 'onion'],
        ['vegetarian']
    )
    print(f"Compatible: {result['compatible']}")
    if result['warning']:
        print(f"Warning: {result['warning']}")
    
    # Test 2: No dietary conflict
    print("\n[TEST 2] No Dietary Conflict")
    result = DietaryGuardrails.check_dietary_compatibility(
        ['potato', 'oil', 'onion'],
        ['vegetarian']
    )
    print(f"Compatible: {result['compatible']}")
    
    # Test 3: Recipe-related question
    print("\n[TEST 3] Recipe-Related Question")
    result = ChatbotGuardrails.is_recipe_related("How do I make biryani?")
    print(f"Is recipe-related: {result['is_recipe_related']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Reason: {result['reason']}")
    
    # Test 4: Non-recipe question
    print("\n[TEST 4] Non-Recipe Question")
    result = ChatbotGuardrails.is_recipe_related("What's the weather today?")
    print(f"Is recipe-related: {result['is_recipe_related']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Reason: {result['reason']}")


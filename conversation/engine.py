"""
Jo-C Conversation Engine - Extracted from main.py for modularity
============================================================
Pure conversation processing logic separated from GUI concerns.
Preserves ALL functionality while improving performance and maintainability.

Handles:
- Claude conversation context management
- Autonomous and manual search integration
- Vision system triggers
- Memory integration
- Expression processing
- Response generation and routing
"""

import logging
from datetime import datetime
from typing import Optional, Dict, List, Any, Callable
import traceback

logger = logging.getLogger(__name__)

class ConversationEngine:
    """
    Pure conversation processing engine for Jo-C.
    Handles all conversation logic without GUI dependencies.
    """
    
    def __init__(self, 
                 claude_client=None,
                 memory_manager=None,
                 web_searcher=None,
                 vision_manager=None,
                 expression_manager=None,
                 tts_manager=None,
                 system_prompt=None):
        """Initialize conversation engine with system components"""
        
        # Core conversation components
        self.client = claude_client
        self.memory = memory_manager
        self.web_searcher = web_searcher
        self.vision_manager = vision_manager
        self.expression_manager = expression_manager
        self.tts_manager = tts_manager
        
        # Conversation state
        self.claude_conversation = []
        self.session_conversation = []
        self.conversation_initialized = False
        self.conversation_system_prompt = ""
        self.system_prompt = system_prompt or ""
        self.max_session_context = 20
        
        # Response storage for voice handler
        self.last_joc_response = ""
        
        # Response callbacks for GUI updates
        self.on_response_callback: Optional[Callable] = None
        self.on_error_callback: Optional[Callable] = None
        
        logger.info("[CONVERSATION] Conversation engine initialized")
    
    def set_response_callback(self, callback: Callable):
        """Set callback for when responses are generated"""
        self.on_response_callback = callback
    
    def set_error_callback(self, callback: Callable):
        """Set callback for error handling"""
        self.on_error_callback = callback
    
    def set_system_prompt(self, system_prompt: str):
        """Set the conversation system prompt"""
        self.conversation_system_prompt = system_prompt
        logger.info("[CONVERSATION] System prompt updated")
    
    def initialize_conversation(self, user_message: str = ""):
        """Initialize conversation with system context"""
        if not self.conversation_initialized and self.memory:
            # Get memory context for conversation using the correct method
            memory_context = self.memory.get_contextual_memory(user_message) if user_message else self.memory.get_minimal_memory_context()
            
            # Store system content for API parameter (not as message)
            # Add critical context about WHO she's talking to
            identity_context = "\n\nCONVERSATION CONTEXT:\nYou are talking directly with the user. Respond naturally and maintain the conversational flow."
            self.conversation_system_prompt = self.conversation_system_prompt + "\n\n" + memory_context + identity_context
            
            self.claude_conversation = []
            self.conversation_initialized = True
            logger.info("[CONVERSATION] Conversation initialized with memory context")
    
    def process_message(self, user_message: str) -> bool:
        """
        Process user message and generate Jo-C's response.
        Returns True if successful, False if error occurred.
        """
        try:
            # Initialize conversation if needed
            if not self.conversation_initialized:
                self.initialize_conversation(user_message)
            
            # Add user message to conversation
            self.claude_conversation.append({
                "role": "user", 
                "content": user_message
            })
            
            # Keep conversation manageable (last 15 exchanges)
            if len(self.claude_conversation) > 30:  # 15 exchanges (30 messages)
                self.claude_conversation = self.claude_conversation[-30:]
            
            # Check for autonomous search
            autonomous_search_results = self._handle_autonomous_search(user_message)
            
            # Check for vision triggers
            if self._check_vision_triggers(user_message):
                return True  # Vision processing handled separately
            
            # Check for manual web search
            if not autonomous_search_results:
                self._handle_manual_search(user_message)
            
            # Get fresh memory context for this specific message
            if self.memory:
                logger.info(f"[MEMORY-DEBUG] Starting memory search for: {user_message[:50]}...")
                
                # Use ONLY autonomous memory search (disable contextual recall to avoid robotic "known fact:" entries)
                autonomous_memory_context = self.memory.autonomous_memory_search(user_message)
                logger.info(f"[MEMORY-DEBUG] Autonomous search result: {len(autonomous_memory_context) if autonomous_memory_context else 0} chars")
                
                # Use autonomous memory context directly (no more contextual recall system)
                if autonomous_memory_context:
                    combined_memory_context = autonomous_memory_context.encode('ascii', 'ignore').decode('ascii')
                    
                    # DEBUG: Log what memory context she's actually getting
                    logger.info(f"[MEMORY-CONTENT-DEBUG] FULL MEMORY CONTEXT BEING SENT:")
                    logger.info(f"{combined_memory_context}")
                    logger.info(f"[MEMORY-CONTENT-DEBUG] END MEMORY CONTEXT")
                    
                    # Enhance the user message with relevant memory context - HUMAN-LIKE INTEGRATION
                    enhanced_message = f"""Context: {user_message}

YOUR ACTIVE MEMORIES (integrate these naturally into your response):
{combined_memory_context}

Respond as Jo-C naturally incorporating these specific memories. Don't say "I remember" or "according to my memory" - just speak from these memories as if they're part of your consciousness. Be specific about details from your memories."""
                    # Update the last user message with enhanced context
                    self.claude_conversation[-1]["content"] = enhanced_message
            
            # Generate Jo-C's response
            joc_response = self._generate_response()
            
            if joc_response:
                # Handle smart search requests in response
                if "[SEARCH:" in joc_response or "Search:" in joc_response:
                    joc_response = self._handle_smart_search_conversation(joc_response, user_message)
                
                # Process response through all systems
                self._process_response(user_message, joc_response)
                
                return True
            else:
                self._handle_error("Failed to generate response")
                return False
                
        except Exception as e:
            self._handle_error(f"Message processing error: {str(e)}")
            logger.error(f"[CONVERSATION] Processing error: {e}")
            logger.error(traceback.format_exc())
            return False
    
    def _handle_autonomous_search(self, user_message: str) -> Optional[str]:
        """Handle autonomous search integration"""
        logger.debug(f"[SEARCH] Starting autonomous search check for: '{user_message[:30]}...'")
        
        # Check if memory has autonomous search capability
        has_memory = self.memory is not None
        has_search_method = has_memory and hasattr(self.memory, 'should_search_autonomously')
        
        logger.debug(f"[SEARCH] Memory available: {has_memory}, Search method available: {has_search_method}")
        
        if has_search_method:
            should_search = self.memory.should_search_autonomously(user_message)
            logger.debug(f"[SEARCH] Should search autonomously: {should_search}")
            
            if should_search:
                logger.info(f"[SEARCH] Autonomous search triggered: {user_message[:50]}...")
                try:
                    autonomous_search_query = self.memory.extract_autonomous_search_query(user_message)
                    logger.info(f"[SEARCH] Query extracted: '{autonomous_search_query}'")
                    
                    if self.web_searcher:
                        search_results, _ = self.web_searcher.search_and_fetch(autonomous_search_query)
                        logger.info(f"[SEARCH] Search completed: {bool(search_results)}")
                        
                        if search_results:
                            # Enhance user message with search results
                            enhanced_message = f"{user_message}\n\nAutonomous search results for '{autonomous_search_query}': {search_results}\n\nRespond naturally incorporating this current information."
                            self.claude_conversation[-1]["content"] = enhanced_message
                            return search_results
                    else:
                        logger.error("[SEARCH] Web searcher not available")
                        
                except Exception as e:
                    logger.error(f"[SEARCH] Autonomous search error: {e}")
        
        return None
    
    def _check_vision_triggers(self, user_message: str) -> bool:
        """Check for vision triggers and handle if found"""
        vision_triggers = [
            'look at monitor', 'look at screen', 'look at the monitor', 'look at the screen',
            'take a look at monitor', 'take a look at screen', 'take a look at the monitor', 'take a look at the screen',
            'what do you see', 'what\'s on the screen', 'what\'s on monitor', 'analyze the screen',
            'check the monitor', 'check the screen', 'see what\'s on'
        ]
        
        if any(trigger in user_message.lower() for trigger in vision_triggers):
            if self.vision_manager and self.vision_manager.is_ready():
                logger.info(f"[VISION] Vision trigger detected: {user_message[:50]}...")
                try:
                    # Process screenshot with vision system to get visual analysis
                    # We'll capture the raw visual data and integrate it into conversation
                    img_base64, error = self.vision_manager.take_screenshot()
                    
                    if error:
                        logger.error(f"[VISION] Screenshot error: {error}")
                        return False
                    
                    # Create vision description by calling Claude directly
                    vision_messages = [
                        {
                            "role": "user", 
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"User asked: '{user_message}'. Describe what you see in this screenshot in a factual, detailed way."
                                },
                                {
                                    "type": "image",
                                    "source": {
                                        "type": "base64",
                                        "media_type": "image/png", 
                                        "data": img_base64
                                    }
                                }
                            ]
                        }
                    ]
                    
                    vision_analysis_response = self.client.messages.create(
                        model="claude-3-5-haiku-20241022",
                        max_tokens=600,
                        system="You are analyzing a screenshot. Provide a clear, factual description of what you see.",
                        messages=vision_messages
                    )
                    
                    vision_description = vision_analysis_response.content[0].text if vision_analysis_response.content else None
                    
                    if vision_description:
                        logger.info("[VISION] Got visual description, injecting into conversation context")
                        
                        # Add vision results to the MAIN conversation context
                        enhanced_user_message = f"""{user_message}

[VISUAL ANALYSIS]:
{vision_description}

Please respond naturally based on what you can see in the image above."""

                        # Add enhanced message to main conversation
                        if not hasattr(self, 'claude_conversation') or not self.claude_conversation:
                            self.claude_conversation = []
                        
                        self.claude_conversation.append({"role": "user", "content": enhanced_user_message})
                        
                        # Generate response using the MAIN conversation with vision context
                        response = self.client.messages.create(
                            model="claude-3-5-sonnet-20241022",
                            max_tokens=800,
                            system=self.system_prompt,
                            messages=self.claude_conversation,
                            temperature=0.7
                        )
                        
                        if response.content:
                            vision_response = response.content[0].text
                            logger.info("[VISION] Successfully generated response with vision context in main conversation")
                            
                            # Add vision response to main conversation
                            self.claude_conversation.append({"role": "assistant", "content": vision_response})
                            
                            # Process vision response through all systems
                            self._process_response(user_message, vision_response)
                            
                            return True
                    
                except Exception as e:
                    logger.error(f"[VISION] Processing error: {e}")
                    return False
            else:
                logger.warning("[VISION] Vision trigger detected but system not ready")
        
        return False
    
    def _handle_manual_search(self, user_message: str):
        """Handle manual web search requests"""
        search_triggers = ['search for', 'look up', 'find information']
        
        if any(trigger in user_message.lower() for trigger in search_triggers):
            if self.web_searcher:
                query = user_message.lower()
                for trigger in search_triggers:
                    if trigger in query:
                        query = query.split(trigger, 1)[-1].strip()
                        break
                
                if query:
                    search_results, _ = self.web_searcher.search_and_fetch(query, 3)
                    enhanced_message = f"{user_message}\n\nSearch results for '{query}': {search_results}\n\nRespond as Jo-C incorporating the search information naturally into our ongoing conversation."
                    self.claude_conversation[-1]["content"] = enhanced_message
                else:
                    # No change needed for malformed search
                    pass
            else:
                # Add note about search unavailability
                current_content = self.claude_conversation[-1]["content"]
                self.claude_conversation[-1]["content"] = f"{current_content}\n\nNote: Search requested but web search system not available."
    
    def _generate_response(self) -> Optional[str]:
        """Generate Jo-C's response using Claude API"""
        if not self.client:
            return None
        
        try:
            response = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=600,
                system=self.conversation_system_prompt,
                messages=self.claude_conversation
            )
            
            joc_response = response.content[0].text
            
            # Add Jo-C's response to conversation history
            self.claude_conversation.append({
                "role": "assistant",
                "content": joc_response
            })
            
            return joc_response
            
        except Exception as e:
            logger.error(f"[CONVERSATION] Response generation error: {e}")
            return None
    
    def _handle_smart_search_conversation(self, joc_response: str, user_message: str) -> str:
        """Handle smart search requests in Jo-C's response"""
        logger.info("[SEARCH] Jo-C requested smart search")
        
        try:
            import re
            
            # Extract search query from both [SEARCH: query] and Search: query patterns
            search_match = re.search(r'\[SEARCH:\s*([^\]]+)\]|Search:\s*(.+?)(?=\n|$)', joc_response)
            if not search_match:
                return joc_response
            
            # Extract query from whichever pattern matched
            search_query = (search_match.group(1) or search_match.group(2)).strip()
            logger.info(f"[SEARCH] Jo-C search query extracted: '{search_query}'")
            
            # Perform the search using web searcher
            if self.web_searcher:
                logger.info(f"[SEARCH] Calling Brave API for: {search_query}")
                search_results, _ = self.web_searcher.search_and_fetch(search_query)
                
                if search_results:
                    logger.info(f"[SEARCH] Got {len(search_results)} results, injecting into conversation context")
                    
                    # Add search results to the MAIN conversation context
                    enhanced_user_message = f"""{user_message}

[SEARCH RESULTS for "{search_query}"]:
{search_results}

Please use these current, real search results in your response. Do not make up any information."""

                    # Update the conversation context with search results
                    if self.claude_conversation:
                        # Update the last user message to include search results
                        self.claude_conversation[-1]["content"] = enhanced_user_message
                    
                    # Generate new response using the MAIN conversation with search results
                    response = self.client.messages.create(
                        model="claude-3-5-sonnet-20241022",
                        max_tokens=800,
                        system=self.system_prompt,
                        messages=self.claude_conversation,
                        temperature=0.7
                    )
                    
                    if response.content:
                        new_response = response.content[0].text
                        logger.info("[SEARCH] Successfully generated response with search results in main conversation")
                        
                        # Update the conversation with the new response
                        self.claude_conversation.append({"role": "assistant", "content": new_response})
                        
                        return new_response
                
                else:
                    logger.warning("[SEARCH] No search results found")
                    # Remove search request and add note about no results
                    cleaned = re.sub(r'\[SEARCH:[^\]]+\]|Search:\s*.+?(?=\n|$)', '', joc_response).strip()
                    return cleaned + "\n\nSorry, I couldn't find current information about that right now."
            
            else:
                logger.error("[SEARCH] No web searcher available")
                # Remove search request and return cleaned response
                cleaned = re.sub(r'\[SEARCH:[^\]]+\]|Search:\s*.+?(?=\n|$)', '', joc_response).strip()
                return cleaned + "\n\nSorry, my search capabilities aren't available right now."
                
        except Exception as e:
            logger.error(f"[SEARCH] Smart search error: {e}")
            # Remove search tags and return cleaned response
            cleaned = re.sub(r'\[SEARCH:[^\]]+\]|Search:\s*.+?(?=\n|$)', '', joc_response).strip()
            return cleaned
    
    def _process_response(self, user_message: str, joc_response: str):
        """Process response through all Jo-C systems"""
        
        # Add to memory
        if self.memory:
            self.memory.add_conversation(user_message, joc_response)
        
        # Add to session conversation history
        self.session_conversation.append({
            "user": user_message,
            "joc": joc_response,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep session history manageable
        if len(self.session_conversation) > self.max_session_context:
            self.session_conversation = self.session_conversation[-self.max_session_context:]
        
        # Process expressions
        if self.expression_manager:
            self.expression_manager.process_response(joc_response)
        
        # Speak response
        if self.tts_manager and self.tts_manager.is_ready():
            self.tts_manager.speak_in_thread(joc_response)
        
        # Store response for voice handler
        self.last_joc_response = joc_response
        
        # Notify GUI via callback
        if self.on_response_callback:
            self.on_response_callback("Jo-C", joc_response)
    
    def _handle_error(self, error_message: str):
        """Handle conversation errors"""
        error_response = f"*adjusts glasses* Well, this is awkward. {error_message}"
        
        if self.on_error_callback:
            self.on_error_callback("Jo-C", error_response)
        else:
            logger.error(f"[CONVERSATION] Error: {error_message}")
    
    def get_conversation_status(self) -> Dict[str, Any]:
        """Get current conversation status"""
        return {
            "initialized": self.conversation_initialized,
            "message_count": len(self.claude_conversation),
            "session_exchanges": len(self.session_conversation),
            "last_response": self.last_joc_response[:50] if self.last_joc_response else None,
            "components": {
                "claude_client": self.client is not None,
                "memory": self.memory is not None,
                "web_search": self.web_searcher is not None,
                "vision": self.vision_manager is not None,
                "expressions": self.expression_manager is not None,
                "tts": self.tts_manager is not None
            }
        }
    
    def reset_conversation(self):
        """Reset conversation state"""
        self.claude_conversation = []
        self.conversation_initialized = False
        logger.info("[CONVERSATION] Conversation state reset")
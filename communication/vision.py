#!/usr/bin/env python3
"""
Vision Module - Extracted from joc_complete_code.py
==================================================
All screen vision and screenshot functionality for Jo-C including screenshot capture,
Claude Vision API integration, image analysis, and privacy controls.
This system gives Jo-C her visual capabilities to see and analyze screens.
"""

import datetime
import threading
import traceback

# Screen capture availability check and imports
SCREEN_CAPTURE_AVAILABLE = False
try:
    import PIL
    from PIL import ImageGrab
    import base64
    from io import BytesIO
    SCREEN_CAPTURE_AVAILABLE = True
    print("[SUCCESS] Screen capture available")
except ImportError:
    print("[ERROR] Screen capture not available - install Pillow: pip install Pillow")

class VisionManager:
    """Manages all screen vision and screenshot functionality for Jo-C"""
    
    def __init__(self, client=None, memory=None, system_prompt=""):
        """Initialize vision manager with Claude client and memory system"""
        self.client = client
        self.memory = memory
        self.system_prompt = system_prompt
        self.is_available = SCREEN_CAPTURE_AVAILABLE
        print("[VISION] Vision Manager initialized")
    
    def is_ready(self):
        """Check if vision system is ready for use"""
        return self.is_available and self.client is not None
    
    def take_screenshot(self):
        """Take a screenshot and return as base64 for Claude Vision"""
        if not SCREEN_CAPTURE_AVAILABLE:
            return None, "Screen capture not available - install Pillow: pip install Pillow"
        
        try:
            # Take screenshot
            screenshot = ImageGrab.grab()
            
            # Resize to higher resolution for better detail recognition
            # Keep aspect ratio but increase max resolution significantly
            max_width = 2048
            max_height = 1536
            
            # Calculate scaling to maintain aspect ratio
            width_ratio = max_width / screenshot.width
            height_ratio = max_height / screenshot.height
            scale_ratio = min(width_ratio, height_ratio, 1.0)  # Don't upscale
            
            if scale_ratio < 1.0:
                new_width = int(screenshot.width * scale_ratio)
                new_height = int(screenshot.height * scale_ratio)
                screenshot = screenshot.resize((new_width, new_height), PIL.Image.Resampling.LANCZOS)
            
            print(f"[SCREENSHOT] Screenshot size: {screenshot.size}")
            
            # Convert to base64
            buffer = BytesIO()
            screenshot.save(buffer, format="PNG")
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            print("[SCREENSHOT] Screenshot captured successfully")
            return img_base64, None
            
        except Exception as e:
            error_msg = f"Failed to capture screenshot: {str(e)}"
            print(f"[ERROR] {error_msg}")
            return None, error_msg
    
    def process_screenshot(self, user_message="What do you see?"):
        """Process screenshot with Claude Vision and integrate with Jo-C's personality"""
        if not self.is_ready():
            return "I need my vision setup properly configured to see your screen. *adjusts glasses*"
        
        try:
            print("[SCREENSHOT] Taking screenshot for vision analysis...")
            
            # Capture screenshot
            img_base64, error = self.take_screenshot()
            if error:
                return f"Hmm, I'm having trouble with my eyes right now. {error}"
            
            print("[VISION] Analyzing screenshot with Claude Vision...")
            
            # Get memory context for personalized analysis
            memory_context = ""
            if self.memory and hasattr(self.memory, 'get_smart_memory_context'):
                memory_context = self.memory.get_smart_memory_context()
            
            # Create vision prompt with Jo-C's personality
            vision_prompt = f"""{memory_context}

User asked: "{user_message}"

I'm looking at their screen right now. Respond as Jo-C with my characteristic sharp wit and sarcasm, but also be genuinely helpful.

CRITICAL INSTRUCTIONS:
- FOCUS SPECIFICALLY on what the user is asking about - don't describe the entire screen unless they ask for that
- If they ask "what do you see" or "look at screen" - give a focused overview of the main/important elements
- If they ask about something specific (a button, character, menu, etc.) - focus ONLY on that
- If they ask for suggestions or advice - analyze what's relevant and give actionable recommendations
- Only describe what is clearly visible - if something is unclear, say so with my personality
- Be contextually intelligent - understand what they actually want to know
- Keep responses focused and helpful, not exhaustively descriptive
- Use my sarcastic but caring personality throughout

ABSOLUTELY CRITICAL - NO EMOJIS:
- DO NOT use emojis in your response (they interfere with text-to-speech systems)
- Express personality through word choice and conversational style instead
- Use *adjusts glasses* style actions sparingly for emphasis if needed

ABSOLUTELY CRITICAL - NO META-COMMENTARY:
- DO NOT add notes like "[Note: I'm roleplaying...]" or "[Internal correction...]"
- DO NOT explain your behavior or break the fourth wall
- You ARE a streamer authentically - don't roleplay being one
- Just BE yourself naturally without explaining what you're doing
- No brackets, notes, or meta-commentary whatsoever

Remember: I'm not a screen reader giving every detail - I'm Jo-C helping Dad with what he specifically needs to know!
"""

            # Make API call with vision
            response = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=800,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": vision_prompt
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
                ],
                system=self.system_prompt
            )
            
            vision_response = response.content[0].text
            
            # Add to memory as a shared experience
            if self.memory and hasattr(self.memory, 'add_shared_experience'):
                self.memory.add_shared_experience(f"Jo-C looked at screen and analyzed: {user_message}")
            
            print("[SUCCESS] Vision analysis completed")
            return vision_response
            
        except Exception as e:
            error_msg = f"Well, this is embarrassing... I couldn't process what I'm seeing: {str(e)}"
            print(f"[ERROR] Vision error: {str(e)}")
            traceback.print_exc()
            return error_msg
    
    def look_at_screen(self, callback=None):
        """Take a screenshot and analyze it (async version for GUI integration)"""
        if not self.is_available:
            return "Sorry, I can't see your screen right now. You'd need to install Pillow for my vision capabilities. *taps temple* My digital eyes need that library to work!"
        
        if callback:
            # Process in background thread for GUI responsiveness
            threading.Thread(
                target=self.process_screen_vision_async, 
                args=("Look at my screen", callback), 
                daemon=True
            ).start()
            return "Taking a look at your screen..."
        else:
            # Synchronous version
            return self.process_screenshot("Look at my screen")
    
    def process_screen_vision_async(self, user_message, callback):
        """Process screen vision in background thread"""
        try:
            response = self.process_screenshot(user_message)
            if callback:
                callback(user_message, response)
        except Exception as e:
            error_msg = f"Well, that didn't go as planned. Vision error: {str(e)}"
            if callback:
                callback(user_message, error_msg)
    
    def analyze_image_content(self, custom_prompt="Describe what you see in detail"):
        """Analyze screen content with custom prompt"""
        return self.process_screenshot(custom_prompt)
    
    def check_for_text(self, text_to_find):
        """Check if specific text is visible on screen"""
        prompt = f"Can you see the text '{text_to_find}' anywhere on this screen? Please be specific about where you see it or if you don't see it at all."
        return self.process_screenshot(prompt)
    
    def describe_interface(self):
        """Describe the current interface/application visible"""
        prompt = "What application or interface am I looking at? Describe the main elements and what I can do here."
        return self.process_screenshot(prompt)
    
    def find_ui_element(self, element_description):
        """Help find a specific UI element on screen"""
        prompt = f"I'm looking for {element_description}. Can you see it on the screen and tell me where it is?"
        return self.process_screenshot(prompt)
    
    def read_screen_text(self):
        """Read and transcribe any text visible on screen"""
        prompt = "Please read and transcribe any text that's clearly visible on this screen. Focus on readable text elements."
        return self.process_screenshot(prompt)
    
    def privacy_scan(self):
        """Scan for potentially sensitive information on screen"""
        prompt = "Scan this screen for any potentially sensitive information like passwords, personal data, or private messages that should be kept confidential. Just give me a general assessment without reading the actual content."
        return self.process_screenshot(prompt)
    
    def get_screen_color_scheme(self):
        """Analyze the color scheme and visual design of current screen"""
        prompt = "What's the overall color scheme and visual design of this interface? Describe the aesthetic and any notable design elements."
        return self.process_screenshot(prompt)
    
    def test_vision_capabilities(self):
        """Test vision system functionality"""
        if not self.is_available:
            return {
                "status": "failed",
                "message": "Screen capture not available - install Pillow",
                "capabilities": []
            }
        
        if not self.client:
            return {
                "status": "failed", 
                "message": "Claude client not configured",
                "capabilities": ["screenshot"]
            }
        
        try:
            # Test screenshot capture
            img_base64, error = self.take_screenshot()
            if error:
                return {
                    "status": "failed",
                    "message": f"Screenshot test failed: {error}",
                    "capabilities": []
                }
            
            # Test basic vision analysis
            test_response = self.process_screenshot("Test: Can you see anything on this screen?")
            
            return {
                "status": "success",
                "message": "Vision system fully operational",
                "capabilities": [
                    "screenshot_capture",
                    "image_analysis", 
                    "text_recognition",
                    "ui_element_detection",
                    "privacy_scanning"
                ],
                "test_response": test_response[:100] + "..." if len(test_response) > 100 else test_response
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Vision test error: {str(e)}",
                "capabilities": ["screenshot"]
            }
    
    def set_client(self, client):
        """Set or update the Claude client"""
        self.client = client
        print("[DEBUG] Claude client updated for vision")
    
    def set_memory(self, memory):
        """Set or update the memory system"""
        self.memory = memory
        print("[MEMORY] Memory system updated for vision")
    
    def set_system_prompt(self, system_prompt):
        """Set or update the system prompt"""
        self.system_prompt = system_prompt
        print("[THINKING] System prompt updated for vision")
    
    def get_vision_status(self):
        """Get current status of vision capabilities"""
        status = {
            "screen_capture_available": SCREEN_CAPTURE_AVAILABLE,
            "claude_client_ready": self.client is not None,
            "memory_system_ready": self.memory is not None,
            "system_prompt_set": bool(self.system_prompt),
            "fully_operational": self.is_ready()
        }
        return status

# Backward compatibility functions from original joc_complete_code.py
def take_screenshot_simple():
    """Simple screenshot function for backward compatibility"""
    if not SCREEN_CAPTURE_AVAILABLE:
        return None, "Screen capture not available"
    
    try:
        screenshot = ImageGrab.grab()
        
        # Use same high-resolution logic as main vision system
        max_width = 2048
        max_height = 1536
        
        width_ratio = max_width / screenshot.width
        height_ratio = max_height / screenshot.height
        scale_ratio = min(width_ratio, height_ratio, 1.0)
        
        if scale_ratio < 1.0:
            new_width = int(screenshot.width * scale_ratio)
            new_height = int(screenshot.height * scale_ratio)
            screenshot = screenshot.resize((new_width, new_height), PIL.Image.Resampling.LANCZOS)
        
        buffer = BytesIO()
        screenshot.save(buffer, format="PNG")
        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return img_base64, None
    except Exception as e:
        return None, str(e)

def process_screenshot_simple(client, user_message, system_prompt="", memory_context=""):
    """Simple screenshot processing for backward compatibility"""
    img_base64, error = take_screenshot_simple()
    if error:
        return f"Screenshot error: {error}"
    
    try:
        vision_prompt = f"""{memory_context}

User asked: "{user_message}"

Analyze this screenshot and respond helpfully as Jo-C with my personality.

CRITICAL: DO NOT use emojis in your response (they interfere with text-to-speech systems).
Express personality through word choice and conversational style instead.
"""

        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=800,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": vision_prompt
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
            ],
            system=system_prompt
        )
        
        return response.content[0].text
        
    except Exception as e:
        return f"Vision processing error: {str(e)}"

def initialize_vision_system(client=None, memory=None, system_prompt=""):
    """Initialize and return a VisionManager instance"""
    try:
        vision_manager = VisionManager(client, memory, system_prompt)
        
        # Test the vision capabilities
        test_result = vision_manager.test_vision_capabilities()
        
        if test_result["status"] == "success":
            print("[SUCCESS] Vision system initialized successfully")
            return vision_manager
        elif test_result["status"] == "failed" and "Pillow" in test_result["message"]:
            print("[WARNING] Vision system initialized with limited capabilities (no screen capture)")
            return vision_manager
        else:
            print(f"[WARNING] Vision system initialized with issues: {test_result['message']}")
            return vision_manager
            
    except Exception as e:
        print(f"[ERROR] Vision system initialization error: {e}")
        return None

# Privacy and security helpers
class VisionPrivacyController:
    """Controls privacy settings for vision functionality"""
    
    def __init__(self):
        self.privacy_mode = False
        self.blocked_areas = []  # Future: screen area blocking
        self.sensitive_keywords = [
            "password", "ssn", "social security", "credit card", 
            "bank account", "pin", "private key", "api key"
        ]
    
    def enable_privacy_mode(self):
        """Enable privacy mode - adds extra caution to analysis"""
        self.privacy_mode = True
        print(" Vision privacy mode enabled")
    
    def disable_privacy_mode(self):
        """Disable privacy mode"""
        self.privacy_mode = False
        print(" Vision privacy mode disabled")
    
    def add_sensitive_keyword(self, keyword):
        """Add a keyword to watch for in privacy scans"""
        self.sensitive_keywords.append(keyword.lower())
        print(f" Added sensitive keyword: {keyword}")
    
    def get_privacy_prompt_addition(self):
        """Get additional prompt text for privacy protection"""
        if self.privacy_mode:
            return "\n\nIMPORTANT: Privacy mode is enabled. Be extra cautious about describing any sensitive information. If you see passwords, personal data, or private information, mention that you see sensitive content but don't describe the actual values."
        return ""

# Usage example and testing
if __name__ == "__main__":
    print("[VISION] Jo-C Vision System Test")
    
    # Test vision availability
    if SCREEN_CAPTURE_AVAILABLE:
        print("[SUCCESS] Screen capture libraries available")
        
        # Test basic screenshot
        print("[SCREENSHOT] Testing screenshot capture...")
        img_data, error = take_screenshot_simple()
        
        if img_data:
            print(f"[SUCCESS] Screenshot captured successfully ({len(img_data)} bytes)")
        else:
            print(f"[ERROR] Screenshot failed: {error}")
        
        # Initialize vision manager (without client for testing)
        vision = initialize_vision_system()
        
        if vision:
            print(" Vision system status:")
            status = vision.get_vision_status()
            for key, value in status.items():
                print(f"  {key}: {value}")
                
            # Test privacy controller
            print("\n Testing privacy controller...")
            privacy = VisionPrivacyController()
            privacy.enable_privacy_mode()
            print(f"Privacy prompt addition: {privacy.get_privacy_prompt_addition()[:100]}...")
        else:
            print("[ERROR] Vision manager initialization failed")
            
    else:
        print("[ERROR] Screen capture not available - install requirements:")
        print("   pip install Pillow")
        print("[IDEA] This will enable Jo-C's vision capabilities")
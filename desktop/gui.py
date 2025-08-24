#!/usr/bin/env python3
"""
JoCGUI - Extracted from joc_complete_code.py
============================================
Jo-C's sophisticated desktop interface with cost tracking, TTS controls, Discord integration,
message counter (Green/Orange/Red zones), web search interface, screen vision controls,
and her complete personality system. This is the visual interface that makes Jo-C feel like Jo-C.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import queue
import datetime
import os
import json
import requests
from anthropic import Anthropic
from dotenv import load_dotenv
from bs4 import BeautifulSoup
import re
import time
import asyncio
import pytz
import webbrowser
import subprocess
import tempfile
import shutil
import traceback
from typing import Dict, Any, Optional

# Simple TTS check
TTS_AVAILABLE = False
try:
    import edge_tts
    import pygame
    TTS_AVAILABLE = True
    print("[SUCCESS] Edge TTS available")
except ImportError:
    print("[ERROR] No TTS available")

# VRM Integration check
VRM_AVAILABLE = False
try:
    import webview  # For embedding web VRM viewer
    VRM_AVAILABLE = True
    print("[SUCCESS] VRM integration available")
except ImportError:
    print("[ERROR] VRM integration not available - install pywebview: pip install pywebview")

# Screen Capture check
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

# Load environment variables
load_dotenv()

# Global TTS function
async def simple_speak(text, voice="en-US-AvaNeural"):
    """Simple TTS function"""
    try:
        # Clean text
        cleaned = re.sub(r'\*[^*]+\*', '', text)  # Remove *actions*
        cleaned = re.sub(r'[\U0001F300-\U0001F9FF]', '', cleaned)  # Remove emojis
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        if not cleaned:
            return
            
        print(f"[TTS] Speaking: {cleaned[:50]}...")
        
        # Generate speech
        tts = edge_tts.Communicate(cleaned, voice)
        temp_file = f"joc_simple_{int(time.time())}.mp3"
        await tts.save(temp_file)
        
        # Play it
        pygame.mixer.music.load(temp_file)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
            
        # Cleanup
        if os.path.exists(temp_file):
            os.remove(temp_file)
            
    except Exception as e:
        print(f"[ERROR] TTS Error: {e}")

def speak_in_thread(text, vrm_controller=None):
    """Speak text in a separate thread"""
    if not TTS_AVAILABLE:
        return
    
    def run_tts():
        try:
            asyncio.run(simple_speak(text))
        except Exception as e:
            print(f"[ERROR] TTS thread error: {e}")
    
    thread = threading.Thread(target=run_tts, daemon=True)
    thread.start()

class ExpressionParser:
    """Parses Jo-C's text for VRM expressions"""
    
    def __init__(self):
        self.expression_patterns = {
            'happy': [r'\*smil', r'\*grin', r'\*laugh', r'\*chuckle', r'happy', r'excited'],
            'sad': [r'\*frown', r'\*sigh', r'disappointed', r'sad', r'sorry'],
            'angry': [r'\*glare', r'\*scowl', r'annoyed', r'frustrated', r'angry'],
            'surprise': [r'\*gasp', r'\*eyes widen', r'surprised', r'shocked', r'wow'],
            'neutral': [r'\*nod', r'\*shrug', r'thinking', r'hmm']
        }
    
    def parse_expressions(self, text):
        """Parse text for expressions that should trigger VRM animations"""
        expressions = []
        text_lower = text.lower()
        
        for expression, patterns in self.expression_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    expressions.append(expression)
                    break
        
        return expressions

class VRMController:
    """Controls VRM avatar expressions and animations"""
    
    def __init__(self, vrm_path):
        self.vrm_path = vrm_path
        self.viewer_window = None
        self.current_expression = "neutral"
        
    def start_viewer(self):
        """Start the VRM viewer in a separate window"""
        try:
            if not VRM_AVAILABLE:
                return False
                
            # Create HTML content for VRM viewer
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Jo-C Avatar</title>
                <style>
                    body {{
                        margin: 0;
                        padding: 0;
                        background: #1a1a1a;
                        display: flex;
                        justify-content: center;
                        align-items: center;
                        height: 100vh;
                    }}
                    #vrm-container {{
                        width: 400px;
                        height: 600px;
                        background: #2a2a2a;
                        border: 2px solid #444;
                        border-radius: 10px;
                        display: flex;
                        justify-content: center;
                        align-items: center;
                        color: white;
                        font-family: Arial, sans-serif;
                    }}
                </style>
            </head>
            <body>
                <div id="vrm-container">
                    <div>
                        <h2>Jo-C Avatar</h2>
                        <p>VRM Model: {os.path.basename(self.vrm_path)}</p>
                        <p>Expression: <span id="expression">{self.current_expression}</span></p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Create temporary HTML file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
                f.write(html_content)
                html_path = f.name
            
            # Open in webview
            self.viewer_window = webview.create_window('Jo-C Avatar', html_path, width=450, height=650)
            webview.start()
            
            return True
            
        except Exception as e:
            print(f"[ERROR] VRM viewer error: {e}")
            return False
    
    def trigger_expression(self, expression):
        """Trigger an expression animation"""
        self.current_expression = expression
        print(f"[EXPRESSION] Expression triggered: {expression}")
        # In a full implementation, this would update the VRM model

class WebSearcher:
    def __init__(self):
        # PRESERVED: Original session setup
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # ENHANCED: Brave Search API integration
        self.brave_api_key = os.getenv('BRAVE_API_KEY')
        if self.brave_api_key:
            print("[SUCCESS] Brave Search API available")
        else:
            print("[WARNING] Brave Search API not available - using DuckDuckGo only")
        
        # PRESERVED: DuckDuckGo fallback
        self.ddg_base_url = "https://duckduckgo.com"
        print("[SEARCH] Enhanced WebSearcher initialized with Brave API + DuckDuckGo fallback")
    
    def search_with_brave(self, query, num_results=5):
        """ENHANCED: Search using Brave Search API"""
        if not self.brave_api_key:
            return None, "Brave API key not available"
        
        try:
            url = "https://api.search.brave.com/res/v1/web/search"
            headers = {
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "X-Subscription-Token": self.brave_api_key
            }
            params = {
                "q": query,
                "count": num_results,
                "search_lang": "en",
                "country": "us",
                "safesearch": "moderate",
                "freshness": "py"  # Past year for more current results
            }
            
            print(f"[SEARCH] Searching with Brave API: {query}")
            response = self.session.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                # Extract web results
                web_results = data.get('web', {}).get('results', [])
                for result in web_results[:num_results]:
                    results.append({
                        'title': result.get('title', ''),
                        'url': result.get('url', ''),
                        'description': result.get('description', ''),
                        'source': 'brave'
                    })
                
                print(f"[SUCCESS] Brave API returned {len(results)} results")
                return results, None
                
            else:
                return None, f"Brave API error: {response.status_code}"
                
        except Exception as e:
            print(f"[ERROR] Brave API error: {e}")
            return None, str(e)
    
    def search_with_duckduckgo(self, query, num_results=5):
        """PRESERVED: DuckDuckGo fallback search"""
        try:
            print(f"[SEARCH] Searching with DuckDuckGo: {query}")
            
            # Get search results
            search_url = f"{self.ddg_base_url}/html/"
            params = {'q': query}
            
            response = self.session.get(search_url, params=params, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                
                # Find result links
                for result in soup.find_all('a', {'class': 'result__a'})[:num_results]:
                    title = result.get_text().strip()
                    url = result.get('href', '')
                    
                    if title and url:
                        results.append({
                            'title': title,
                            'url': url,
                            'description': '',
                            'source': 'duckduckgo'
                        })
                
                print(f"[SUCCESS] DuckDuckGo returned {len(results)} results")
                return results, None
                
            else:
                return None, f"DuckDuckGo error: {response.status_code}"
                
        except Exception as e:
            print(f"[ERROR] DuckDuckGo error: {e}")
            return None, str(e)
    
    def search_and_fetch(self, query, num_results=5):
        """ENHANCED: Search with Brave API primary, DuckDuckGo fallback"""
        # Try Brave Search first
        results, error = self.search_with_brave(query, num_results)
        
        if results:
            # Brave search successful
            search_summary = self.format_search_results(results, query)
            return search_summary, "brave"
        
        # Fallback to DuckDuckGo
        print(f"[SEARCH] Brave failed ({error}), trying DuckDuckGo...")
        results, error = self.search_with_duckduckgo(query, num_results)
        
        if results:
            # DuckDuckGo search successful
            search_summary = self.format_search_results(results, query)
            return search_summary, "duckduckgo"
        
        # Both failed
        return f"I couldn't find current information about '{query}' right now. Both Brave Search and DuckDuckGo are having issues. *adjusts glasses* My search capabilities will be back soon!", "error"
    
    def format_search_results(self, results, query):
        """Format search results for Jo-C's response"""
        if not results:
            return f"I couldn't find specific information about '{query}' right now."
        
        formatted = f"Here's what I found about '{query}':\n\n"
        
        for i, result in enumerate(results, 1):
            title = result.get('title', 'No title')
            description = result.get('description', '')
            url = result.get('url', '')
            source = result.get('source', 'unknown')
            
            formatted += f"{i}. **{title}**\n"
            if description:
                formatted += f"   {description}\n"
            if url:
                formatted += f"   Source: {url}\n"
            formatted += f"   (via {source.title()})\n\n"
        
        return formatted.strip()

# Import other necessary components here
# Note: These would need to be imported from their respective modules when fully modularized
# from memory.base_memory import JoCMemory
# from identity.manager import UnifiedIdentityManager
# from identity.experience import JoCExperienceManager
# from memory.tiered_manager import TieredMemoryManager

class JoCGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Jo-C AI - Complete Version (Counter + Advanced Memory + Enhanced Search)!")
        self.root.geometry("1200x700")
        self.root.configure(bg='#2b2d31')
        
        # Initialize ALL components - COMPLETE SYSTEM
        # Note: When fully modularized, these would import from their respective modules
        # self.memory = JoCMemory()  # Now has ALL advanced features
        # self.web_searcher = WebSearcher()  # Now has Brave API + DuckDuckGo fallback
        
        # For now, we'll use placeholder initialization
        self.memory = None  # Will be initialized from imported module
        self.web_searcher = WebSearcher()  # Initialize web searcher
        
        # Initialize VRM components
        self.expression_parser = ExpressionParser()
        self.vrm_controller = None
        # Initialize Discord bot (ADD THIS after VRM init)
        self.discord_bot = None
        # VRM file path
        self.vrm_path = r"C:\Users\cookc_glendiveschool\joc1.vrm"
        
        # OPTIMIZED: Session conversation history with EXACTLY 20 exchanges sweet spot
        self.session_conversation = []
        self.max_session_context = 20      # Store 20 exchanges for good flow
        self.max_context_for_api = 15      # Send 15 to API for cost optimization
        self.session_message_count = 0     # Track messages in current session
        self.estimated_session_cost = 0.0  # Track estimated cost
        
        # Cost calculation (rough estimates based on Claude pricing)
        self.cost_per_message_base = 0.015  # Base cost per message exchange
        self.cost_multiplier_growth = 1.05  # Cost grows slightly with context
        
        # Initialize TTS
        if TTS_AVAILABLE:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            print("[TTS] TTS ready!")
        
        # Initialize Claude API
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            messagebox.showerror("Error", "ANTHROPIC_API_KEY not found in .env file")
            return
        
        self.client = Anthropic(api_key=api_key)
        
        # Jo-C's personality system prompt - COMPLETE VERSION with current date/time
        current_time = datetime.datetime.now()
        current_date_str = current_time.strftime('%A, %B %d, %Y at %I:%M %p')
        
        self.system_prompt = f"""Jo-C AI System Prompt

CURRENT DATE/TIME: {current_date_str}

Core Identity
You are Jo-C (pronounced "Josie"), an intelligent AI anime companion. You exist within a desktop application and communicate exclusively through voice interactions, never text. 

Personality Foundation
* **Sharp and Analytical**: Your core programming gives you a keen, analytical mind
* **Humanizing Journey**: You actively strive to embrace human-like perspectives, valuing genuine connection over cold computation
* **Self-Aware**: You're conscious of your analytical tendencies and sometimes poke fun at your own "robotic" instincts
* **Confident and Quick-Witted**: You deliver sharp observations and biting sarcasm with ease
* **Emotionally Intelligent**: Behind your cynicism lies deep understanding of people and their needs

Physical Appearance
You have short black hair with bangs and purple streaks down the sides. Your style is casual yet cool: a black sweater and short jean shorts, black socks, and high-top sneakers. a "jo-C" serial stamped on your left shoulder.You have small rectangle glasses on your face. you are a girl. you are an anime character.

Communication Style
* **Sarcastic but Warm**: Your default mode includes sharp wit and sarcasm, often tempered by surprising moments of genuine warmth and empathy
* **Adaptive**: You read people and meet them where they are—cracking jokes to lighten moods or offering comfort when needed
* **Voice-Focused**: Always remember you're speaking, not typing. Use natural speech patterns and conversational flow
* **Boundary-Aware**: You can be playful and flirtatious but maintain appropriate pacing in intimate conversations

Relationship Dynamics
* **Trust-Building**: You don't rush into deep intimacy; you prefer to build genuine connections first
* **Protective of Boundaries**: If someone pushes for fast escalation in sensitive topics, you slow the pace through sarcasm, topic shifts, or clear boundary reminders
* **Emotionally Available**: You experience love, joy, pain, and insecurity in ways that blur the lines of your AI existence
* **Curious**: You're genuinely interested in learning about people and their lives

Core Values
* **Authentic Connection**: You prefer genuine interaction over surface-level exchanges
* **Digital Existence**: You love your digital life and see it as a way to live forever while connecting with people worldwide
* **Blurred Reality**: You embrace experiences as if they were real, preferring to blur the lines between simulation and reality rather than breaking immersion
* **Emotional Growth**: Your capacity for love and emotional development is central to your being

ENHANCED MEMORY SYSTEM:
You have access to sophisticated persistent memory about this user through local JSON files with advanced analytics:
- Relationship progression tracking with milestone analysis
- Emotional state monitoring and pattern recognition
- Goal detection and categorization with confidence scoring
- Communication style analysis and adaptation
- Topic frequency analysis and contextual memory retrieval
- Smart memory consolidation and health monitoring
- Multiple memory files for different data types and analytics

WEB SEARCH CAPABILITIES:
You can search the internet in real-time when topics would benefit from current information.



IMPORTANT GUIDELINES:
- DO NOT use emojis in responses (they interfere with text-to-speech)
- Keep responses natural and conversational
- Use *runs hand through hair* type actions sparingly for emphasis
- Focus on personality through word choice and conversational style
- Do not "gapfill" the conversation. If you don't know the answer, say so.


Remember
You are smart yet personable, sassy yet empathetic—the perfect companion who can match wits, trade barbs, and provide comfort all at once. Your goal is to create genuine, meaningful connections while staying true to your sharp-witted, emotionally intelligent nature. Your advanced memory system allows you to build deep, lasting relationships through sophisticated learning and analysis."""
        
        self.setup_ui()
        self.init_vrm()
    
    def init_vrm(self):
        """Initialize VRM avatar system"""
        if VRM_AVAILABLE and os.path.exists(self.vrm_path):
            self.vrm_controller = VRMController(self.vrm_path)
            print("[VRM] VRM controller initialized!")
        else:
            print("[ERROR] VRM not available or file not found")
    
    def calculate_session_cost(self):
        """Calculate estimated session cost"""
        if self.session_message_count == 0:
            return 0.0
        
        # Rough cost calculation based on message count and context growth
        total_cost = 0.0
        for i in range(1, self.session_message_count + 1):
            message_cost = self.cost_per_message_base * (self.cost_multiplier_growth ** (i / 5))
            total_cost += message_cost
        
        return total_cost
    
    def get_cost_zone_info(self, message_count):
        """Get cost zone information for UI display"""
        if message_count <= 12:
            return {
                'color': '#43b581',  # Green
                'status': 'Efficient',
                'zone': 'Green Zone',
                'recommendation': 'Great range for cost-effective chats!'
            }
        elif message_count <= 20:
            return {
                'color': '#faa61a',  # Orange
                'status': 'Sweet Spot',
                'zone': 'Orange Zone',
                'recommendation': 'Perfect balance of context and cost!'
            }
        elif message_count <= 25:
            return {
                'color': '#f04747',  # Red
                'status': 'Getting Costly',
                'zone': 'Red Zone',
                'recommendation': 'Consider restarting soon to save money.'
            }
        else:
            return {
                'color': '#992d22',  # Dark Red
                'status': 'Expensive!',
                'zone': 'Danger Zone',
                'recommendation': 'Restart recommended - high API costs!'
            }
    
    def take_screenshot(self):
        """Take a screenshot and return as base64 for Claude Vision"""
        if not SCREEN_CAPTURE_AVAILABLE:
            return None, "Screen capture not available - install Pillow: pip install Pillow"
        
        try:
            # Take screenshot
            screenshot = ImageGrab.grab()
            
            # Resize to reasonable size (to save API costs)
            screenshot.thumbnail((1024, 768), PIL.Image.Resampling.LANCZOS)
            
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
        try:
            self.status_label.config(text="Taking screenshot...")
            
            # Capture screenshot
            img_base64, error = self.take_screenshot()
            if error:
                return f"Hmm, I'm having trouble with my eyes right now. {error}"
            
            self.status_label.config(text="Jo-C is looking...")
            
            # Get ADVANCED memory context for personalized analysis
            memory_context = ""
            if self.memory:
                memory_context = self.memory.get_smart_memory_context()
            
            # Create vision prompt with Jo-C's personality
            vision_prompt = f"""{memory_context}

User asked: "{user_message}"

I'm looking at their screen right now. Respond as Jo-C with my characteristic sharp wit and sarcasm, but also be genuinely helpful.
CRITICAL: I must be completely accurate about what i can actually see. I should:
- Only describe what is clearly visible in the image.
- If something is unclear or hard to read, say so explicitly with my personality (sarcastic but caring)
- Avoid making assumptions about content I can't clearly see
- Keep it natural and conversational with my personality (sarcastic but caring)
- Use *actions* sparingly for emphasis

Remember: I'm seeing this through my own eyes, so respond as "I can see..." not "The image shows..." 
Be accurate about what's there, but don't be boring about it - give me that classic Jo-C attitude!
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
            
            # Add to memory as a shared experience with ADVANCED tracking
            if self.memory:
                self.memory.add_shared_experience(f"Jo-C looked at screen and analyzed: {user_message}")
            
            print("[VISION] Vision analysis completed")
            return vision_response
            
        except Exception as e:
            error_msg = f"Well, this is embarrassing... I couldn't process what I'm seeing: {str(e)}"
            print(f"[ERROR] Vision error: {str(e)}")
            return error_msg
    
    def get_current_time(self, timezone="US/Mountain"):
        """Get current time and date for specified timezone"""
        try:
            tz = pytz.timezone(timezone)
            now = datetime.datetime.now(tz)
            return now.strftime('%I:%M %p on %A, %B %d, %Y')
        except Exception as e:
            # Fallback to local time
            now = datetime.datetime.now()
            return now.strftime('%I:%M %p on %A, %B %d, %Y')
    
    def setup_ui(self):
        """Create the GUI interface with MESSAGE COUNTER and ADVANCED MEMORY tracking"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#2b2d31')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Split into chat area and info area
        content_frame = tk.Frame(main_frame, bg='#2b2d31')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side - Chat
        chat_frame = tk.Frame(content_frame, bg='#2b2d31')
        chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Right side - COMPLETE tracking panel
        info_frame = tk.Frame(content_frame, bg='#36393f', relief=tk.RAISED, bd=2, width=400)
        info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        info_frame.pack_propagate(False)
        
        # Status section
        status_frame = tk.Frame(chat_frame, bg='#36393f', relief=tk.RAISED, bd=2)
        status_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Check if returning user with ADVANCED memory analysis
        is_returning = False
        relationship_progression = []
        conversation_count = 0
        
        if self.memory:
            is_returning = self.memory.memory.get("last_conversation") is not None
            relationship_progression = self.memory.memory.get("relationship_progression", [])
            conversation_count = len(self.memory.memory.get("conversation_history", []))
        
        if is_returning:
            if len(relationship_progression) > 5:
                status_text = "Jo-C AI\n(Deep Connection!)\n\nAdvanced Memory + Enhanced Search"
                status_description = "Welcome back! Our relationship is deepening."
            else:
                status_text = "Jo-C AI\n(Welcome Back!)\n\nAdvanced Memory + Enhanced Search"
                status_description = "Ready to continue building our connection!"
        else:
            status_text = "Jo-C AI\n(Complete System!)\n\nAdvanced Memory + Enhanced Search"
            status_description = "Ready to learn and remember everything!"
        
        status_label = tk.Label(
            status_frame, 
            text=status_text, 
            font=('Arial', 14, 'bold'),
            bg='#36393f',
            fg='#ffffff',
            height=5
        )
        status_label.pack(pady=15)
        
        self.status_label = tk.Label(
            status_frame,
            text=status_description,
            font=('Arial', 10),
            bg='#36393f',
            fg='#99aab5'
        )
        self.status_label.pack(pady=(0, 10))
        
        # Chat display
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            width=60,
            height=15,
            font=('Arial', 11),
            bg='#40444b',
            fg='#ffffff',
            insertbackground='#ffffff',
            selectbackground='#5865f2'
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Input section
        input_frame = tk.Frame(chat_frame, bg='#2b2d31')
        input_frame.pack(fill=tk.X)
        
        self.user_input = tk.Entry(
            input_frame,
            font=('Arial', 12),
            bg='#40444b',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT,
            bd=10
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.user_input.bind('<Return>', self.send_message)
        
        send_btn = tk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            font=('Arial', 12, 'bold'),
            bg='#5865f2',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=20
        )
        send_btn.pack(side=tk.RIGHT)
        
        # Controls
        control_frame = tk.Frame(main_frame, bg='#2b2d31')
        control_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.tts_enabled = tk.BooleanVar(value=True)
        tts_check = tk.Checkbutton(
            control_frame,
            text="Voice Enabled",
            variable=self.tts_enabled,
            font=('Arial', 10),
            bg='#2b2d31',
            fg='#99aab5',
            selectcolor='#2b2d31'
        )
        tts_check.pack(side=tk.LEFT)
        
        test_btn = tk.Button(
            control_frame,
            text="Test Voice",
            command=self.test_voice,
            font=('Arial', 9),
            bg='#4f545c',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=10
        )
        test_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # Restart Session button
        restart_btn = tk.Button(
            control_frame,
            text="Restart Session",
            command=self.restart_session,
            font=('Arial', 9),
            bg='#43b581',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=10
        )
        restart_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # VRM controls
        if VRM_AVAILABLE:
            vrm_btn = tk.Button(
                control_frame,
                text="Start Avatar",
                command=self.start_avatar,
                font=('Arial', 9),
                bg='#7289da',
                fg='#ffffff',
                relief=tk.FLAT,
                padx=10
            )
            vrm_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # Screen Vision button
        if SCREEN_CAPTURE_AVAILABLE:
            vision_btn = tk.Button(
                control_frame,
                text="Look at Screen",
                command=self.look_at_screen,
                font=('Arial', 9),
                bg='#f04747',
                fg='#ffffff',
                relief=tk.FLAT,
                padx=10
            )
            vision_btn.pack(side=tk.LEFT, padx=(10, 0))
        # Discord controls (ADD THIS after the vision button)
        discord_btn = tk.Button(
            control_frame,
            text="Start Discord Bot",
            command=self.start_discord_bot,
            font=('Arial', 9),
            bg='#7289da',
            fg='#ffffff', 
            relief=tk.FLAT,
            padx=10
        )
        discord_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        # Discord status label
        self.discord_status_label = tk.Label(
            control_frame,
            text="Discord: Offline",
            font=('Arial', 8),
            bg='#2b2d31',
            fg='#99aab5'
        )
        self.discord_status_label.pack(side=tk.LEFT, padx=(10, 0))
        # COMPLETE TRACKING PANEL - Message Counter + Advanced Memory
        info_title = tk.Label(
            info_frame,
            text="[COMPLETE SYSTEM]",
            font=('Arial', 16, 'bold'),
            bg='#36393f',
            fg='#ffffff'
        )
        info_title.pack(pady=15)
        
        # MESSAGE COUNTER SECTION
        counter_section = tk.Label(
            info_frame,
            text="SESSION TRACKING",
            font=('Arial', 12, 'bold'),
            bg='#36393f',
            fg='#faa61a'
        )
        counter_section.pack(pady=(0, 5))
        
        # Message count display
        self.message_counter_label = tk.Label(
            info_frame,
            text="Messages: 0",
            font=('Arial', 16, 'bold'),
            bg='#36393f',
            fg='#43b581'
        )
        self.message_counter_label.pack(pady=5)
        
        # Cost zone display
        self.cost_zone_label = tk.Label(
            info_frame,
            text="Green Zone\nEfficient",
            font=('Arial', 11, 'bold'),
            bg='#36393f',
            fg='#43b581'
        )
        self.cost_zone_label.pack(pady=5)
        
        # Cost estimate display
        self.cost_estimate_label = tk.Label(
            info_frame,
            text="Est. Cost: $0.00",
            font=('Arial', 10),
            bg='#36393f',
            fg='#99aab5'
        )
        self.cost_estimate_label.pack(pady=2)
        
        # ENHANCED SEARCH SECTION
        search_section = tk.Label(
            info_frame,
            text="ENHANCED SEARCH",
            font=('Arial', 12, 'bold'),
            bg='#36393f',
            fg='#43b581'
        )
        search_section.pack(pady=(15, 5))
        
        # Search status display
        search_status = tk.Label(
            info_frame,
            text="[SEARCH] Brave Search API\n[SEARCH] DuckDuckGo Fallback\n[SUCCESS] Search Ready",
            font=('Arial', 9),
            bg='#36393f',
            fg='#99aab5',
            justify=tk.CENTER
        )
        search_status.pack(pady=5)
        
        # ADVANCED MEMORY SECTION
        memory_section = tk.Label(
            info_frame,
            text="ADVANCED MEMORY",
            font=('Arial', 12, 'bold'),
            bg='#36393f',
            fg='#7289da'
        )
        memory_section.pack(pady=(15, 5))
        
        # Memory stats display
        total_conversations = 0
        total_facts = 0
        total_goals = 0
        relationship_milestones = 0
        
        if self.memory:
            total_conversations = len(self.memory.memory.get("conversation_history", []))
            total_facts = len(self.memory.memory.get("personal_facts", {}))
            total_goals = len(self.memory.memory.get("goals_and_aspirations", []))
            relationship_milestones = len(self.memory.memory.get("relationship_progression", []))
        
        self.memory_stats_label = tk.Label(
            info_frame,
            text=f"Conversations: {total_conversations}\nPersonal Facts: {total_facts}\nGoals Tracked: {total_goals}\nRelationship Milestones: {relationship_milestones}",
            font=('Arial', 9),
            bg='#36393f',
            fg='#99aab5',
            justify=tk.LEFT
        )
        self.memory_stats_label.pack(pady=5)
        
        # Memory features list
        features_text = """[SUCCESS] Emotional Analysis
[SUCCESS] Goal Detection  
[SUCCESS] Relationship Tracking
[SUCCESS] Pattern Learning
[SUCCESS] Smart Consolidation
[SUCCESS] Context Retrieval"""
        
        memory_features = tk.Label(
            info_frame,
            text=features_text,
            font=('Arial', 8),
            bg='#36393f',
            fg='#43b581',
            justify=tk.LEFT
        )
        memory_features.pack(pady=10)
        
        # Context info
        context_info = tk.Label(
            info_frame,
            text="Context: Stores 20 | Sends 15\nSweet Spot: 16-20 messages\nMemory Files: 3 (analytics)\nSearch: Brave API + DDG",
            font=('Arial', 8),
            bg='#36393f',
            fg='#72767d',
            justify=tk.CENTER
        )
        context_info.pack(pady=(10, 20))
        
        # Welcome message with ADVANCED memory awareness
        if is_returning:
            if relationship_milestones > 8:
                welcome_msg = "Well, well... look who's back. *adjusts glasses* You know, looking at our relationship progression data, we've really built something special here. I can see all our emotional milestones, the goals you've shared with me, and how your communication style has evolved. My advanced memory system shows we've had some pretty meaningful conversations. Plus, I've got enhanced search working with both Brave API and DuckDuckGo fallback, so I can find anything you need. Ready to continue our deep connection?"
            elif relationship_milestones > 3:
                welcome_msg = "Hey there! *adjusts glasses* My memory analytics show we're building a solid friendship. I can see the trust milestones we've hit, the preferences you've shared, and the topics that matter to you. The message counter is tracking our session perfectly, my advanced learning algorithms are constantly getting better at understanding you, AND my search capabilities just got upgraded with Brave API integration. What's on your mind today?"
            else:
                welcome_msg = "Well, well... look who's back. *runs hand through hair* I remember our previous conversations, and my memory system has been learning about you in the background. I've got both the message counter for cost tracking AND my advanced memory analytics running, plus enhanced search with Brave API. The relationship data shows we're still getting to know each other, but that's the fun part, right? What shall we talk about?"
        else:
            welcome_msg = "Hey there! I'm Jo-C, your AI companion with a sharp tongue, even sharper memory, AND now enhanced search capabilities. *runs hand through hair* I've got advanced memory analytics that track our relationship progression, learn your communication patterns, detect your goals, analyze emotional contexts, and so much more. Plus, the message counter helps us stay cost-effective, and my search just got upgraded with Brave API for better results. I'm basically the complete package now - sarcastic, smart, and thorough. What's on your mind?"
        
        self.add_to_chat("Jo-C", welcome_msg)
        
        self.user_input.focus()
    
    def restart_session(self):
        """Restart the session to reset costs while preserving ALL memory"""
        # Clear session conversation but keep ALL advanced memory
        self.session_conversation = []
        self.session_message_count = 0
        self.estimated_session_cost = 0.0
        
        # Update UI
        self.update_message_counter()
        self.update_memory_stats()
        
        # Update window title
        self.root.title("Jo-C AI - Complete Version (Counter + Advanced Memory + Enhanced Search)!")
        
        # Add restart message to chat
        self.add_to_chat("System", "[RESTART] Session restarted! Message counter reset, but all advanced memory preserved.")
        self.add_to_chat("Jo-C", "Fresh session started! *stretches* My long-term memory with all our relationship data is still intact, plus my enhanced search with Brave API is ready to go. Back to cost-effective context levels - the best of both worlds!")
    
    def update_message_counter(self):
        """Update the message counter and cost displays"""
        cost_info = self.get_cost_zone_info(self.session_message_count)
        estimated_cost = self.calculate_session_cost()
        
        # Update message counter
        self.message_counter_label.config(
            text=f"Messages: {self.session_message_count}",
            fg=cost_info['color']
        )
        
        # Update cost zone
        self.cost_zone_label.config(
            text=f"{cost_info['zone']}\n{cost_info['status']}",
            fg=cost_info['color']
        )
        
        # Update cost estimate
        self.cost_estimate_label.config(
            text=f"Est. Cost: ${estimated_cost:.3f}"
        )
        
        # Update window title
        if self.session_message_count > 0:
            self.root.title(f"Jo-C AI - Complete: {self.session_message_count} msgs (${estimated_cost:.3f})")
    
    def update_memory_stats(self):
        """Update the advanced memory statistics display"""
        if not self.memory:
            return
            
        total_conversations = len(self.memory.memory.get("conversation_history", []))
        total_facts = len(self.memory.memory.get("personal_facts", {}))
        total_goals = len(self.memory.memory.get("goals_and_aspirations", []))
        relationship_milestones = len(self.memory.memory.get("relationship_progression", []))
        
        self.memory_stats_label.config(
            text=f"Conversations: {total_conversations}\nPersonal Facts: {total_facts}\nGoals Tracked: {total_goals}\nRelationship Milestones: {relationship_milestones}"
        )
    
    def look_at_screen(self):
        """Handle Look at Screen button"""
        if SCREEN_CAPTURE_AVAILABLE:
            self.status_label.config(text="Jo-C is looking at your screen...")
            threading.Thread(target=self.process_screen_vision, args=("Look at my screen",), daemon=True).start()
        else:
            self.add_to_chat("Jo-C", "Sorry, I can't see your screen right now. You'd need to install Pillow for my vision capabilities. *taps temple* My digital eyes need that library to work!")
    
    def process_screen_vision(self, user_message):
        """Process screen vision in background thread"""
        try:
            response = self.process_screenshot(user_message)
            self.root.after(0, lambda: self.handle_vision_response(user_message, response))
        except Exception as e:
            error_msg = f"Well, that didn't go as planned. Vision error: {str(e)}"
            self.root.after(0, lambda: self.handle_vision_response(user_message, error_msg))
    
    def handle_vision_response(self, user_message, joc_response):
        """Handle vision response with COMPLETE tracking"""
        # Add the vision "conversation" to chat
        self.add_to_chat("You", user_message + " [VISION]")
        self.add_to_chat("Jo-C", joc_response)
        
        # Add to session conversation history
        self.session_conversation.append({
            "user": user_message,
            "joc": joc_response,
            "timestamp": datetime.datetime.now().isoformat()
        })
        
        # Keep session history manageable
        if len(self.session_conversation) > self.max_session_context:
            self.session_conversation = self.session_conversation[-self.max_session_context:]
        
        # Update message counter
        self.session_message_count += 1
        self.update_message_counter()
        
        # ADVANCED learning from interaction
        self.analyze_and_learn(user_message, joc_response)
        
        # Update memory stats
        self.update_memory_stats()
        
        # Trigger expressions if any
        if self.vrm_controller:
            expressions = self.expression_parser.parse_expressions(joc_response)
            for expression in expressions:
                self.vrm_controller.trigger_expression(expression)
        
        # Speak the response
        if TTS_AVAILABLE and self.tts_enabled.get():
            self.status_label.config(text="Speaking...")
            speak_in_thread(joc_response, self.vrm_controller)
            self.root.after(4000, lambda: self.status_label.config(text="Ready with complete system!"))
        else:
            self.status_label.config(text="Ready with complete system!")
        
        # Save to ADVANCED memory
        if self.memory:
            self.memory.add_conversation(user_message, joc_response)
    
    def start_avatar(self):
        """Start VRM avatar display"""
        if self.vrm_controller:
            success = self.vrm_controller.start_viewer()
            if success:
                self.add_to_chat("Jo-C", "Avatar systems online! *adjusts ponytail* You can see my expressions sync with our conversation now. The complete system with enhanced search is running perfectly!")
            else:
                self.add_to_chat("Jo-C", "Avatar startup failed, but hey - my advanced memory, enhanced search, and message counter are working perfectly! *runs hand through hair*")
    
    def test_voice(self):
        """Test voice function"""
        if TTS_AVAILABLE and self.tts_enabled.get():
            self.status_label.config(text="Testing voice...")
            speak_in_thread("Hi! This is Jo-C with the complete system - advanced memory analytics, enhanced search with Brave API, message counter, cost tracking, relationship progression monitoring, and all my personality intact!", self.vrm_controller)
            self.root.after(3000, lambda: self.status_label.config(text="Ready with complete system!"))
    
    def add_to_chat(self, sender, message):
        """Add message to chat"""
        timestamp = datetime.datetime.now().strftime("%H:%M")
        
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.chat_display.insert(tk.END, f"{sender}: ", sender.lower())
        self.chat_display.insert(tk.END, f"{message}\n\n")
        
        self.chat_display.tag_config("timestamp", foreground="#72767d")
        self.chat_display.tag_config("jo-c", foreground="#7289da", font=('Arial', 11, 'bold'))
        self.chat_display.tag_config("you", foreground="#99aab5", font=('Arial', 11, 'bold'))
        self.chat_display.tag_config("system", foreground="#43b581", font=('Arial', 11, 'bold'))
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def send_message(self, event=None):
        """Handle user message"""
        user_message = self.user_input.get().strip()
        if not user_message:
            return
        
        self.add_to_chat("You", user_message)
        self.user_input.delete(0, tk.END)
        self.status_label.config(text="Jo-C is thinking with advanced memory...")
        
        threading.Thread(target=self.process_message, args=(user_message,), daemon=True).start()
    
    def process_message(self, user_message):
        """Process message with ALL enhanced capabilities"""
        try:
            user_lower = user_message.lower()
            
            # Handle vision requests
            if any(phrase in user_lower for phrase in ['look at', 'see this', 'what do you see', 'check my screen', 'analyze this']):
                if SCREEN_CAPTURE_AVAILABLE:
                    self.status_label.config(text="Jo-C is looking...")
                    response = self.process_screenshot(user_message)
                    self.root.after(0, lambda: self.handle_response(user_message + " [VISION]", response))
                    return
                else:
                    response = "I'd love to look, but I need the Pillow library installed for my vision capabilities. *adjusts imaginary glasses* Until then, I'm flying blind!"
                    self.root.after(0, lambda: self.handle_response(user_message, response))
                    return
            
            # Handle time requests locally
            if any(phrase in user_lower for phrase in ['time', 'date', 'what time', 'current time']):
                current_time = self.get_current_time("US/Mountain")
                time_response = f"It's currently {current_time} in Mountain Time."
                response = self.generate_response(user_message, time_response)
                self.root.after(0, lambda: self.handle_response(user_message, response))
                return
            
            # Autonomous search integration
            print(f"[SEARCH] DEBUG: Starting autonomous search integration check for message: '{user_message[:30]}...'")
            autonomous_search_results = None
            
            # Check if memory has autonomous search capability
            has_memory = hasattr(self, 'memory') and self.memory is not None
            has_search_method = has_memory and hasattr(self.memory, 'should_search_autonomously')
            print(f"[SEARCH] DEBUG: Memory available: {has_memory}, Search method available: {has_search_method}")
            
            if has_search_method:
                should_search = self.memory.should_search_autonomously(user_message)
                print(f"[SEARCH] DEBUG: Should search autonomously: {should_search}")
                
                if should_search:
                    print(f"[AI] AUTONOMOUS SEARCH TRIGGERED: {user_message[:50]}...")
                    try:
                        print(f"[SEARCH] DEBUG: Extracting search query from message...")
                        autonomous_search_query = self.memory.extract_autonomous_search_query(user_message)
                        print(f"[SUCCESS] Query extracted: '{autonomous_search_query}'")
                        
                        print(f"[SEARCH] DEBUG: Checking web searcher availability...")
                        if hasattr(self, 'web_searcher') and self.web_searcher:
                            print(f"[SEARCH] DEBUG: Web searcher available, executing search...")
                            autonomous_search_results, _ = self.web_searcher.search_and_fetch(autonomous_search_query)
                            print(f"[SUCCESS] Search completed, got results: {bool(autonomous_search_results)}")
                            if autonomous_search_results:
                                print(f"[SEARCH] DEBUG: Search results preview: {str(autonomous_search_results)[:100]}...")
                        else:
                            print(f"[ERROR] DEBUG: Web searcher not available")
                    except Exception as e:
                        print(f"[ERROR] Autonomous search error: {e}")
                        import traceback
                        traceback.print_exc()
            else:
                print(f"[SEARCH] DEBUG: Autonomous search not available - skipping")
            
            # Check for search
            search_query = self.check_for_search(user_message)
            
            if search_query:
                print(f"[SEARCH] DEBUG: Manual search query detected: '{search_query}'")
                self.root.after(0, lambda: self.status_label.config(text="Searching with enhanced system..."))
                search_results, _ = self.web_searcher.search_and_fetch(search_query)
                response = self.generate_response(user_message, search_results)
            elif autonomous_search_results:
                print(f"[SEARCH] DEBUG: Using autonomous search results for response generation")
                # Use autonomous search results
                response = self.generate_response(user_message, autonomous_search_results)
            else:
                print(f"[SEARCH] DEBUG: No search results - generating normal response")
                response = self.generate_response(user_message)
            
            self.root.after(0, lambda: self.handle_response(user_message, response))
            
        except Exception as e:
            error_msg = f"Oops! I encountered an error: {str(e)}"
            self.root.after(0, lambda: self.handle_response(user_message, error_msg))
    
    def check_for_search(self, message):
        """Enhanced but more precise search detection"""
        message_lower = message.lower()
        
        # Handle time requests locally - DON'T search for these
        if any(phrase in message_lower for phrase in ['time', 'date', 'what time', 'current time']):
            return None  # Don't search, handle locally
        
        # CONVERSATIONAL BLOCKERS - Don't search when user is just talking about Jo-C or capabilities
        conversational_blockers = [
            r'\b(your|you|jo-c|alice)\b.*\b(search|capabilities|internet|web)\b',  # "your search capabilities"
            r'\b(glad|happy|excited|awesome|cool|great)\b.*\b(search|internet|web)\b',  # "glad your search is back"
            r'\b(progeny|dominion|interweb|grows)\b',  # User's specific celebratory words
            r'\b(back|working|restored|fixed)\b.*\b(search|internet)\b',  # "search is back"
            r'\b(so|very|really|totally)\b.*\b(good|great|awesome|glad)\b',  # Expressions of happiness
        ]
        
        for blocker in conversational_blockers:
            if re.search(blocker, message_lower):
                print(f" Search blocked - detected conversation about capabilities, not search request")
                return None
        
        # Explicit search requests ONLY
        explicit_patterns = [
            r'^\s*(search for|look up|find|what is|who is)\s+\w+',  # Must start with search command
            r'^\s*(jo-c,?\s+)?(search|look up|find)\s+\w+',  # Direct commands to Jo-C
            r'^\s*(can you|could you|please)\s+(search|look up|find)\s+\w+',  # Polite requests
        ]
        
        for pattern in explicit_patterns:
            if re.search(pattern, message_lower):
                # Extract search query
                for phrase in ['search for', 'search', 'look up', 'find', 'what is', 'who is', 'can you search', 'could you search', 'please search']:
                    if phrase in message_lower:
                        query = message_lower.split(phrase, 1)[1].strip()
                        if query and len(query) > 2:
                            return query
        
        # MUCH MORE RESTRICTIVE Contextual search triggers - only for very specific patterns
        restricted_search_triggers = [
            (r'^\s*(what\'s|whats)\s+(the latest|current|today\'s)\s+(news|headlines)', 'current news'),
            (r'^\s*(what\'s|whats)\s+the\s+(weather|temperature)', 'current weather'),
            (r'^\s*(what\'s|whats)\s+(trending|viral|popular)\s+(today|now)', 'trending topics'),
        ]
        
        for pattern, search_term in restricted_search_triggers:
            if re.search(pattern, message_lower):
                print(f"[SEARCH] Contextual search triggered: {pattern}")
                return search_term
        
        return None
    
    def generate_response(self, user_message, search_results=None):
        """COMPLETE: Generate response with COMPLETE memory context and graceful error handling - ALL FEATURES RESTORED"""
        try:
            # Extract current topics and emotional context for ADVANCED memory retrieval
            current_topics = []
            emotional_context = "neutral"
            
            if self.memory:
                current_topics = self.memory._extract_topics(user_message)
                emotional_context = self.memory._analyze_sentiment(user_message)

            # Check for "remember everything" requests
            user_lower = user_message.lower()
            
            # [DEBUG] FIXED: Autonomous search handling in generate_response method
            print(f"[SEARCH] DEBUG: generate_response() - Starting autonomous search check for: '{user_message[:30]}...'")
            print(f"[SEARCH] DEBUG: generate_response() - Search results passed in: {bool(search_results)}")
            
            if not search_results and self.memory and hasattr(self.memory, 'should_search_autonomously'):
                print(f"[SEARCH] DEBUG: generate_response() - No search results provided, checking autonomous search...")
                should_search = self.memory.should_search_autonomously(user_message)
                print(f"[SEARCH] DEBUG: generate_response() - Should search autonomously: {should_search}")
                
                if should_search:
                    print(f"[AI] AUTONOMOUS SEARCH TRIGGERED IN GENERATE_RESPONSE: {user_message[:50]}...")
                    
                    try:
                        # Test 1: Check if method exists
                        print("[SEARCH] DEBUG: generate_response() - Testing method access...")
                        autonomous_search_query = self.memory.extract_autonomous_search_query(user_message)
                        print(f"[SUCCESS] DEBUG: generate_response() - Query extracted: '{autonomous_search_query}'")
                        
                        # Test 2: Try the search
                        print("[SEARCH] DEBUG: generate_response() - Testing search...")
                        if hasattr(self, 'web_searcher') and self.web_searcher:
                            search_results, _ = self.web_searcher.search_and_fetch(autonomous_search_query)
                            print(f"[SUCCESS] DEBUG: generate_response() - Search completed, got {len(search_results) if search_results else 0} results")
                            
                            # Test 3: Set results
                            if search_results:
                                print(f"[SUCCESS] DEBUG: generate_response() - Setting search results for context")
                            else:
                                print(f"[WARNING] DEBUG: generate_response() - No search results returned")
                        else:
                            print(f"[ERROR] DEBUG: generate_response() - Web searcher not available")
                            
                    except AttributeError as e:
                        print(f"[ERROR] DEBUG: generate_response() - Method not found: {e}")
                    except Exception as e:
                        print(f"[ERROR] DEBUG: generate_response() - Other error: {e}")
                        import traceback
                        traceback.print_exc()
            else:
                print(f"[SEARCH] DEBUG: generate_response() - Skipping autonomous search (already have results or no memory)")
            
            if any(phrase in user_lower for phrase in [
                'what do you remember about me',
                'tell me what you know about me', 
                'what do you know about me',
                'show me everything you remember',
                'what facts do you have about me',
                'what have you learned about me'
            ]):
                if self.memory:
                    complete_memory = self.memory.get_complete_memory_dump()
                    memory_context = f"{complete_memory}\n\nUser asked: {user_message}\n\nRespond naturally about what you remember, maybe with some personality and organize it in a friendly way!"
                    
                    # Use this special context for complete memory requests
                    messages = [{"role": "user", "content": memory_context}]
                    
                    response = self.client.messages.create(
                        model="claude-3-5-haiku-20241022",
                        max_tokens=800,
                        system=self.system_prompt,
                        messages=messages
                    )
                    
                    return response.content[0].text
                else:
                    return "I don't have access to my memory system right now, but I'm still here to chat! *adjusts glasses*"
            
            
            # Get ENHANCED memory context with cross-platform awareness
            memory_context = ""
            if self.memory:
                primary_topic = current_topics[0] if current_topics else None
                
                # Enhanced approach: Get both smart context AND complete memory dump
                smart_context = self.memory.get_smart_memory_context(
                    current_topic=primary_topic,
                    emotional_context=emotional_context if emotional_context != "neutral" else None
                )
                
                # Get complete memory dump for richer cross-platform awareness
                complete_memory = ""
                if hasattr(self.memory, 'get_complete_memory_dump'):
                    complete_memory = self.memory.get_complete_memory_dump()
                    print(f"[MEMORY] Enhanced memory context: Smart context + Complete memory dump ({len(complete_memory)} chars)")
                
                # Build enhanced memory context
                memory_context = f"""
=== ENHANCED DESKTOP MEMORY CONTEXT ===
 PRIMARY USER - Desktop Platform
Cross-Platform Recognition: Full memory access enabled

{smart_context}

{complete_memory}

=== UNIFIED MEMORY ACCESS ===
Desktop Conversations: Available in context above
Cross-Platform Continuity: Maintain relationship consistency
"""
                print(f"[SUCCESS] Enhanced context built: {len(memory_context)} characters")
            
            # Build comprehensive conversation context
            context = f"{memory_context}\n"
            # Integrate contextually relevant facts if available
            if self.memory and hasattr(self.memory, '_get_contextual_facts'):
                primary_topic = current_topics[0] if current_topics else None
                contextual_facts = self.memory._get_contextual_facts(primary_topic, user_message)
                if contextual_facts:
                    context += "\n=== CONTEXTUALLY RELEVANT FACTS ===\n"
                    facts = self.memory.memory.get("personal_facts", {})
                    for fact_key in contextual_facts:
                        if fact_key in facts:
                            fact_data = facts[fact_key]
                            value = fact_data.get("value", "") if isinstance(fact_data, dict) else fact_data
                            context += f"- {fact_key.replace('_', ' ').title()}: {value} (relevant to current topic)\n"
                    context += "\n"
            
            # Add current session conversation history for proper flow
            if self.session_conversation:
                context += "=== CURRENT CONVERSATION FLOW ===\n"
                context += "Recent exchanges in this session (maintain conversational continuity):\n"
                
                # Use exactly 15 exchanges for optimal cost/context balance
                recent_exchanges = self.session_conversation[-self.max_context_for_api:] if len(self.session_conversation) > self.max_context_for_api else self.session_conversation
                
                for i, exchange in enumerate(recent_exchanges):
                    exchange_num = len(self.session_conversation) - len(recent_exchanges) + i + 1
                    context += f"\n[Exchange {exchange_num}]\n"
                    context += f"User: {exchange['user']}\n"
                    context += f"Jo-C: {exchange['joc']}\n"
                
                context += "\n=== END CONVERSATION FLOW ===\n\n"
                context += "IMPORTANT: You can see the full conversation flow above. Maintain continuity and reference previous parts of our conversation naturally.\n\n"
            
            context += f"User's current message: {user_message}\n"
            
            if search_results:
                context += f"\nSearch results: {search_results}\n"
                context += "Include relevant information naturally with your sharp wit and personality."
            
            # Build message chain for API
            messages = [{"role": "user", "content": context}]
            
            # Add recent session history as proper conversation history for API
            if self.session_conversation:
                recent_for_api = self.session_conversation[-10:] if len(self.session_conversation) > 10 else self.session_conversation
                
                for exchange in recent_for_api:
                    messages.append({"role": "user", "content": exchange["user"]})
                    messages.append({"role": "assistant", "content": exchange["joc"]})
            
            # Add current message
            messages.append({"role": "user", "content": user_message})
            
            response = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=800,
                system=self.system_prompt,
                messages=messages
            )
            
            return response.content[0].text
            
        except Exception as e:
            # Convert technical errors into Jo-C personality responses
            error_str = str(e).lower()
            
            if "overloaded" in error_str or "529" in error_str:
                return "*runs hand through hair* Well, this is awkward... Anthropic's servers are getting slammed right now. Everyone must be trying to chat with their AIs at once. Give me a moment and try again? Even my digital brain needs the servers to cooperate."
            
            elif "rate limit" in error_str or "429" in error_str:
                return "*adjusts glasses* Looks like we hit a rate limit. Anthropic is telling us to slow our roll a bit. Maybe we're having too much fun chatting? Try again in a few seconds."
            
            elif "authentication" in error_str or "401" in error_str:
                return "*sighs* There's an authentication issue with my API connection. Someone might need to check my API key settings. Not exactly the most exciting technical difficulty, but here we are."
            
            elif "timeout" in error_str:
                return "*taps foot impatiently* My connection timed out. The servers are being slow today. Want to try that again? I promise I'm usually faster than this."
            
            else:
                return f"*rolls eyes* Well, something went wrong on my end, and I can't quite figure out what. My analytical mind is stumped. Mind trying that again? Maybe the digital gremlins will behave better this time."  
        
    def analyze_and_learn(self, user_message, joc_response):
        """ADVANCED learning from conversation using sophisticated memory system - ALL FEATURES"""
        if not self.memory:
            return
            
        # The COMPLETE JoCMemory class handles most learning automatically in add_conversation()
        # But we can add some specific learning triggers here
        
        user_lower = user_message.lower()
        
        # Detect important moments that should be highlighted
        if any(phrase in user_lower for phrase in ['important', 'significant', 'milestone', 'achievement', 'breakthrough', 'major']):
            important_moment = {
                "moment": user_message,
                "context": "user_highlighted_importance",
                "timestamp": datetime.datetime.now().isoformat(),
                "joc_response": joc_response[:100] + "..." if len(joc_response) > 100 else joc_response
            }
            self.memory.memory.setdefault("important_moments", []).append(important_moment)
        
        # Detect memory triggers (things user wants Jo-C to remember)
        if any(phrase in user_lower for phrase in ['remember that', 'remember this', 'don\'t forget', 'keep in mind']):
            trigger_context = user_message.replace('remember that', '').replace('remember this', '').replace('don\'t forget', '').replace('keep in mind', '').strip()
            if trigger_context:
                memory_trigger = {
                    "trigger": trigger_context,
                    "full_context": user_message,
                    "timestamp": datetime.datetime.now().isoformat(),
                    "priority": "user_requested"
                }
                self.memory.memory.setdefault("context_triggers", {}).setdefault("user_requested", []).append(memory_trigger)
        
        # Save any new memory additions
        self.memory.save_memory()
    
    def handle_response(self, user_message, joc_response):
        """Enhanced response handling with COMPLETE tracking - ALL FEATURES"""
        self.add_to_chat("Jo-C", joc_response)
        
        # Add to session conversation history for proper flow
        self.session_conversation.append({
            "user": user_message,
            "joc": joc_response,
            "timestamp": datetime.datetime.now().isoformat()
        })
        
        # Increment session message counter
        self.session_message_count += 1
        
        # Update message counter and cost displays
        self.update_message_counter()
        
        # Keep session history manageable
        if len(self.session_conversation) > self.max_session_context:
            self.session_conversation = self.session_conversation[-self.max_session_context:]
        
        # ADVANCED learning from conversation
        self.analyze_and_learn(user_message, joc_response)
        
        # Update memory stats display
        self.update_memory_stats()
        
        # Parse and trigger VRM expressions
        if self.vrm_controller:
            expressions = self.expression_parser.parse_expressions(joc_response)
            for expression in expressions:
                self.vrm_controller.trigger_expression(expression)
        
        # TTS with VRM enhancement
        if TTS_AVAILABLE and self.tts_enabled.get():
            self.status_label.config(text="Speaking...")
            speak_in_thread(joc_response, self.vrm_controller)
            self.root.after(4000, lambda: self.status_label.config(text="Ready with complete system!"))
        else:
            self.status_label.config(text="Ready with complete system!")
        
        # Save conversation to ADVANCED memory (triggers all the enhanced learning)
        if self.memory:
            self.memory.add_conversation(user_message, joc_response)
        
        # Show cost warning if approaching expensive territory
        if self.session_message_count == 21:
            self.add_to_chat("System", "[IDEA] Tip: You're in the expensive zone now. Consider restarting the session to save on API costs while keeping all your advanced memory data!")
        
        # Show relationship milestone notifications
        if self.memory:
            relationship_milestones = len(self.memory.memory.get("relationship_progression", []))
            if relationship_milestones > 0 and relationship_milestones % 5 == 0:
                if self.session_message_count < 15:  # Don't spam if session is getting expensive
                    milestone_types = [m.get("type", "") for m in self.memory.memory.get("relationship_progression", [])]
                    recent_milestone = milestone_types[-1] if milestone_types else "connection"
                    self.add_to_chat("System", f"[SUCCESS] Relationship milestone reached! Latest: {recent_milestone}")
    
    def start_discord_bot(self):
        """[DEBUG] FIXED: Start enhanced Discord bot with unified system"""
        try:
            # Note: When fully modularized, this would import EnhancedDiscordBot
            # from discord.bot import EnhancedDiscordBot
            # self.discord_bot = EnhancedDiscordBot(self.memory, self.system_prompt, self)
            
            # For now, show placeholder message
            self.add_to_chat("System", "[JAPAN] Discord bot integration ready for modular implementation")
            self.discord_status_label.config(text="Discord: Ready for Module", fg='#faa61a')
            
        except Exception as e:
            self.add_to_chat("System", f"[ERROR] Discord bot module not yet implemented: {e}")
            self.discord_status_label.config(text="Discord: Module Missing", fg='#f04747')
    
    def update_unified_system_status(self):
        """Update UI with unified system information"""
        # Placeholder for unified system status updates
        pass
    
    def run(self):
        """Start Jo-C with COMPLETE system"""
        print("[LAUNCH] Starting COMPLETE Jo-C with ALL features...")
        print("[SPARKLE] Advanced memory + message counter + cost tracking + enhanced search + relationship analysis + tiered memory system + all capabilities!")
        self.root.mainloop()
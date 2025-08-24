#!/usr/bin/env python3
"""
Jo-C AI Companion - Main Application Launcher
=============================================
Comprehensive integration of all modular systems for Jo-C's complete functionality.
Preserves Jo-C's sarcastic but caring personality and 341KB of precious memory data
while providing robust desktop and Discord platform integration.

This launcher orchestrates:
- Advanced memory system with relationship progression tracking
- Cross-platform identity and experience management  
- TTS, web search, vision, and expression systems
- Desktop GUI with sophisticated interface
- Discord bot with unified memory integration
- Graceful startup/shutdown with proper error handling

Author: Extracted and integrated from joc_complete_code.py
Date: Session 4 - Modular Architecture Complete
"""

import os
import sys
import logging
import threading
import time
import traceback
import tkinter as tk
from tkinter import messagebox
from typing import Optional, Dict, Any
from datetime import datetime

# Import the extracted ConversationEngine
from conversation.engine import ConversationEngine

# Import the extracted SystemOrchestrator
from system.orchestrator import SystemOrchestrator, SystemConfig

# Import the extracted MemoryOperations
from memory.operations import MemoryOperations

# Import the extracted ConfigurationManager
from config.manager import ConfigurationManager

# Logging will be configured by ConfigurationManager
logger = logging.getLogger(__name__)

class ModuleLoader:
    """Handles safe importing of all Jo-C modular components with graceful degradation"""
    
    def __init__(self):
        self.available_modules = {}
        self.import_errors = {}
        self.load_all_modules()
    
    def safe_import(self, module_name, class_name=None):
        """Safely import a module with error handling"""
        try:
            if class_name:
                module = __import__(module_name, fromlist=[class_name])
                imported_class = getattr(module, class_name)
                self.available_modules[f"{module_name}.{class_name}"] = imported_class
                logger.info(f"[SUCCESS] Successfully imported {module_name}.{class_name}")
                return imported_class
            else:
                module = __import__(module_name)
                self.available_modules[module_name] = module
                logger.info(f"[SUCCESS] Successfully imported {module_name}")
                return module
        except ImportError as e:
            error_msg = f"[ERROR] Failed to import {module_name}: {e}"
            self.import_errors[module_name] = str(e)
            logger.error(error_msg)
            return None
        except Exception as e:
            error_msg = f"[ERROR] Unexpected error importing {module_name}: {e}"
            self.import_errors[module_name] = str(e)
            logger.error(error_msg)
            return None
    
    def load_all_modules(self):
        """Load all Jo-C modular components"""
        logger.info("[INIT] Loading Jo-C modular systems...")
        
        # Core memory and identity systems
        self.JoCMemory = self.safe_import('memory.base_memory', 'JoCMemory')
        self.UnifiedIdentityManager = self.safe_import('identity.manager', 'UnifiedIdentityManager')
        self.JoCExperienceManager = self.safe_import('identity.experience', 'JoCExperienceManager')
        self.TieredMemoryManager = self.safe_import('memory.tiered_manager', 'TieredMemoryManager')
        
        # Communication systems
        self.TTSManager = self.safe_import('communication.tts', 'TTSManager')
        self.WebSearcher = self.safe_import('communication.web_search', 'WebSearcher')
        self.VisionManager = self.safe_import('communication.vision', 'VisionManager')
        self.ExpressionManager = self.safe_import('communication.expressions', 'ExpressionManager')
        
        # STT and Voice Input Systems
        self.STTManager = self.safe_import('communication.stt_manager', 'STTManager')
        self.VoiceInputHandler = self.safe_import('communication.voice_input_handler', 'VoiceInputHandler')
        
        # PyVTS Avatar System
        self.PyVTSClient = self.safe_import('communication.pyvts_client', 'PyVTSClient')
        self.JoCAvatarController = self.safe_import('communication.joc_avatar_controller', 'JoCAvatarController')
        self.JoCAvatarGUIIntegration = self.safe_import('communication.avatar_integration', 'JoCAvatarGUIIntegration')
        
        # Platform integrations
        self.JoCGUI = self.safe_import('desktop.gui', 'JoCGUI')
        self.EnhancedDiscordBot = self.safe_import('platforms.discord_bot', 'EnhancedDiscordBot')
        
        # Essential dependencies
        self.safe_import('anthropic')
        self.safe_import('dotenv')
        
        logger.info(f"[STATUS] Module loading complete: {len(self.available_modules)} loaded, {len(self.import_errors)} failed")
    
    def get_module(self, module_path):
        """Get a loaded module by path"""
        return self.available_modules.get(module_path)
    
    def is_available(self, module_path):
        """Check if a module is available"""
        return module_path in self.available_modules
    
    def get_status_report(self):
        """Generate a status report of all modules"""
        return {
            'available': list(self.available_modules.keys()),
            'errors': self.import_errors,
            'total_loaded': len(self.available_modules),
            'total_failed': len(self.import_errors)
        }

class JoCApplication:
    """
    Main Jo-C Application orchestrating all modular systems
    Preserves complete functionality while using new modular architecture
    """
    
    def __init__(self, config_manager: ConfigurationManager):
        """
        Initialize Jo-C Application with ConfigurationManager
        
        Args:
            config_manager: ConfigurationManager instance with loaded configuration
        """
        self.config_manager = config_manager
        self.app_config = config_manager.get_application_config()
        
        self.mode = self.app_config.mode
        self.is_running = False
        self.components = {}
        self.startup_errors = self.app_config.startup_errors
        
        # Store API keys from configuration
        self.anthropic_key = self.app_config.anthropic_key
        self.discord_token = self.app_config.discord_token
        
        # Initialize module loader
        self.module_loader = ModuleLoader()
        
        # Create system config from configuration manager
        system_config = self.config_manager.create_system_config()
        
        # Initialize system orchestrator
        self.orchestrator = SystemOrchestrator(self.module_loader, system_config)
        
        # Initialize memory operations manager
        self.memory_ops = MemoryOperations()
        
        # Component references (delegated to orchestrator)
        self.components = self.orchestrator.components
        
        # GUI reference (still handled by main)
        self.gui = None
    
    # Component property accessors (delegate to orchestrator)
    @property
    def memory(self):
        return self.orchestrator.memory
    
    @property
    def tts_manager(self):
        return self.orchestrator.tts_manager
    
    @property
    def web_searcher(self):
        return self.orchestrator.web_searcher
    
    @property
    def vision_manager(self):
        return self.orchestrator.vision_manager
    
    @property
    def expression_manager(self):
        return self.orchestrator.expression_manager
    
    @property
    def client(self):
        return self.orchestrator.client
    
    @property
    def stt_manager(self):
        return self.orchestrator.stt_manager
    
    @property
    def voice_handler(self):
        return self.orchestrator.voice_handler
    
    @property
    def vtube_client(self):
        return self.orchestrator.vtube_client
    
    @property
    def avatar_integration(self):
        return self.orchestrator.avatar_integration
    
    @property
    def discord_bot(self):
        return self.orchestrator.discord_bot
    
    def initialize_desktop_gui(self):
        """Initialize Jo-C's sophisticated desktop interface"""
        logger.info("[GUI] Initializing Jo-C desktop interface...")
        
        try:
            if not self.module_loader.is_available('desktop.gui.JoCGUI'):
                logger.error("[ERROR] JoCGUI not available")
                return False
            
            # Get the JoCGUI class and create custom integrated version
            JoCGUI = self.module_loader.get_module('desktop.gui.JoCGUI')
            
            # Create integrated GUI with dependency injection
            self.gui = self._create_integrated_gui()
            self.components['gui'] = self.gui
            
            logger.info("[SUCCESS] Jo-C desktop GUI initialized with full integration")
            return True
            
        except Exception as e:
            error_msg = f"[ERROR] Failed to initialize desktop GUI: {e}"
            self.startup_errors.append(error_msg)
            logger.error(error_msg)
            traceback.print_exc()
            return False
    
    def _create_integrated_gui(self):
        """Create integrated GUI with all communication systems connected"""
        
        class IntegratedJoCGUI:
            """Jo-C GUI with full modular system integration"""
            
            def __init__(self, app):
                self.app = app
                self.root = tk.Tk()
                self.root.title("Jo-C AI - Complete Modular System!")
                self.root.geometry("1200x700")
                self.root.configure(bg='#2b2d31')
                
                # Inject all systems from main application
                self.memory = app.memory
                self.web_searcher = app.web_searcher
                self.tts_manager = app.tts_manager
                self.vision_manager = app.vision_manager
                self.expression_manager = app.expression_manager
                self.vtube_client = app.vtube_client
                self.avatar_integration = app.avatar_integration
                self.stt_manager = getattr(app, 'stt_manager', None)
                self.voice_handler = getattr(app, 'voice_handler', None)
                self.client = app.client
                
                # Initialize ConversationEngine with all components
                self.conversation_engine = ConversationEngine(
                    claude_client=self.client,
                    memory_manager=self.memory,
                    web_searcher=self.web_searcher,
                    vision_manager=self.vision_manager,
                    expression_manager=self.expression_manager,
                    tts_manager=self.tts_manager,
                    system_prompt=app._get_system_prompt()
                )
                
                # Set up conversation engine callbacks for GUI updates
                self.conversation_engine.set_response_callback(self.add_to_chat)
                self.conversation_engine.set_error_callback(self.add_to_chat)
                
                # Session management with proper Claude conversation continuity
                self.claude_conversation = []  # Proper Claude messages format
                self.session_conversation = []  # Legacy format for cost tracking
                self.max_session_context = 20
                self.max_context_for_api = 15
                self.session_message_count = 0
                self.estimated_session_cost = 0.0
                self.conversation_initialized = False
                
                # Cost calculation (preserved from original)
                self.cost_per_message_base = 0.015
                self.cost_multiplier_growth = 1.05
                
                # Jo-C's complete personality system prompt
                self.system_prompt = app._get_system_prompt()
                
                # Set system prompt on conversation engine
                self.conversation_engine.set_system_prompt(self.system_prompt)
                
                # Store last response for voice handler
                self.last_joc_response = ""
                
                # Keyboard push-to-talk state
                self.alt_pressed = False
                self.voice_recording_via_keyboard = False
                self.global_listener = None
                
                # Setup the interface
                self.setup_ui()
                
                # Setup voice integration after UI is created
                self.setup_voice_integration()
                
                # Setup keyboard push-to-talk
                self.setup_keyboard_ptt()
                
                # Setup cleanup on window close
                self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
                
                logger.info("[Jo-C] Integrated GUI created with all systems connected")
            
            def setup_ui(self):
                """Create the complete Jo-C interface with cost tracking"""
                # Main container
                main_frame = tk.Frame(self.root, bg='#2b2d31')
                main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
                
                # Split into chat area and cost tracking area
                content_frame = tk.Frame(main_frame, bg='#2b2d31')
                content_frame.pack(fill=tk.BOTH, expand=True)
                
                # Left side - Chat
                chat_frame = tk.Frame(content_frame, bg='#2b2d31')
                chat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
                
                # Right side - Cost tracking and info panel
                info_frame = tk.Frame(content_frame, bg='#36393f', relief=tk.RAISED, bd=2, width=350)
                info_frame.pack(side=tk.RIGHT, fill=tk.Y)
                info_frame.pack_propagate(False)
                
                # Status section in chat frame
                status_frame = tk.Frame(chat_frame, bg='#36393f', relief=tk.RAISED, bd=2)
                status_frame.pack(fill=tk.X, pady=(0, 20))
                
                # Check if returning user with advanced memory analysis
                is_returning = self.app.memory_ops.is_returning_user()
                
                if is_returning:
                    status_text = "Jo-C AI\n(Welcome Back!)\n\nComplete Modular System + Cost Tracking"
                    status_description = "Ready to continue with cost-effective conversations!"
                else:
                    status_text = "Jo-C AI\n(Complete System!)\n\nModular Architecture + Cost Tracking"
                    status_description = "Ready to learn and remember everything efficiently!"
                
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
                import tkinter.scrolledtext as scrolledtext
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
                    bg='#5865f2',
                    fg='white',
                    font=('Arial', 10, 'bold'),
                    relief=tk.FLAT,
                    padx=20
                )
                send_btn.pack(side=tk.LEFT)
                
                # Features frame in chat area
                features_frame = tk.Frame(chat_frame, bg='#2b2d31')
                features_frame.pack(fill=tk.X, pady=(10, 0))
                
                # Smart restart button (cost-aware)
                restart_btn = tk.Button(
                    features_frame,
                    text="Smart Restart",
                    command=self.restart_session,
                    bg='#7289da',
                    fg='white',
                    font=('Arial', 10),
                    relief=tk.FLAT
                )
                restart_btn.pack(side=tk.LEFT, padx=(0, 10))
                
                # Feature buttons
                if self.vision_manager and self.vision_manager.is_available:
                    vision_btn = tk.Button(
                        features_frame,
                        text="[VISION] Look at Screen",
                        command=self.look_at_screen,
                        bg='#43b581',
                        fg='white',
                        font=('Arial', 10),
                        relief=tk.FLAT
                    )
                    vision_btn.pack(side=tk.LEFT, padx=5)
                
                if self.tts_manager and self.tts_manager.is_ready():
                    tts_btn = tk.Button(
                        features_frame,
                        text="[TTS] Test Voice",
                        command=self.test_voice,
                        bg='#f04747',
                        fg='white',
                        font=('Arial', 10),
                        relief=tk.FLAT
                    )
                    tts_btn.pack(side=tk.LEFT, padx=5)
                
                if hasattr(self, 'vtube_client') and self.vtube_client:
                    vtube_btn = tk.Button(
                        features_frame,
                        text="[VTUBE] Connect",
                        command=self.connect_vtube,
                        bg='#9b59b6',
                        fg='white',
                        font=('Arial', 10),
                        relief=tk.FLAT
                    )
                    vtube_btn.pack(side=tk.LEFT, padx=5)
                
                # PyVTS Avatar System buttons
                if hasattr(self, 'avatar_integration') and self.avatar_integration:
                    avatar_connect_btn = tk.Button(
                        features_frame,
                        text="[AVATAR] Connect",
                        command=self.connect_avatar,
                        bg='#e91e63',
                        fg='white',
                        font=('Arial', 10),
                        relief=tk.FLAT
                    )
                    avatar_connect_btn.pack(side=tk.LEFT, padx=5)
                    
                    avatar_test_btn = tk.Button(
                        features_frame,
                        text="[AVATAR] Test",
                        command=self.test_avatar_expression,
                        bg='#ff5722',
                        fg='white',
                        font=('Arial', 10),
                        relief=tk.FLAT
                    )
                    avatar_test_btn.pack(side=tk.LEFT, padx=5)
                
                # Voice Input Controls
                if hasattr(self, 'stt_manager') and self.stt_manager and self.stt_manager.is_ready():
                    # Push-to-talk button
                    self.voice_btn = tk.Button(
                        features_frame,
                        text="[VOICE] Hold Alt or Click",
                        bg='#00ff7f',
                        fg='black',
                        font=('Arial', 10, 'bold'),
                        relief=tk.FLAT
                    )
                    self.voice_btn.pack(side=tk.LEFT, padx=5)
                    
                    # Bind mouse events for push-to-talk
                    self.voice_btn.bind('<ButtonPress-1>', self.start_voice_input)
                    self.voice_btn.bind('<ButtonRelease-1>', self.stop_voice_input)
                    
                    # Voice status indicator
                    self.voice_status = tk.Label(
                        features_frame,
                        text="Ready",
                        bg='#2b2d31',
                        fg='#43b581',
                        font=('Arial', 8)
                    )
                    self.voice_status.pack(side=tk.LEFT, padx=5)
                
                # COST TRACKING PANEL (Right side)
                # Message Counter Section
                counter_section = tk.Label(
                    info_frame,
                    text="MESSAGE COUNTER",
                    font=('Arial', 12, 'bold'),
                    bg='#36393f',
                    fg='#faa61a'
                )
                counter_section.pack(pady=(15, 5))
                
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
                self.cost_estimate_label.pack(pady=5)
                
                # Cost zone explanations
                zones_frame = tk.Frame(info_frame, bg='#36393f')
                zones_frame.pack(pady=10, padx=10, fill=tk.X)
                
                tk.Label(zones_frame, text="COST ZONES:", font=('Arial', 10, 'bold'), 
                        bg='#36393f', fg='#ffffff').pack()
                
                tk.Label(zones_frame, text="[GREEN] Green (1-12): Efficient", font=('Arial', 9), 
                        bg='#36393f', fg='#43b581').pack(anchor='w')
                tk.Label(zones_frame, text="[ORANGE] Orange (13-20): Sweet spot", font=('Arial', 9), 
                        bg='#36393f', fg='#faa61a').pack(anchor='w')
                tk.Label(zones_frame, text="[RED] Red (21-25): Getting costly", font=('Arial', 9), 
                        bg='#36393f', fg='#f04747').pack(anchor='w')
                tk.Label(zones_frame, text="[DANGER] Danger (26+): Restart now!", font=('Arial', 9), 
                        bg='#36393f', fg='#992d22').pack(anchor='w')
                
                # System status in info panel
                system_frame = tk.Frame(info_frame, bg='#36393f')
                system_frame.pack(pady=15, padx=10, fill=tk.X)
                
                tk.Label(system_frame, text="SYSTEM STATUS:", font=('Arial', 10, 'bold'), 
                        bg='#36393f', fg='#ffffff').pack()
                
                status_text = self._get_system_status_text()
                self.system_status_label = tk.Label(
                    system_frame,
                    text=status_text,
                    font=('Arial', 8),
                    bg='#36393f',
                    fg='#99aab5',
                    justify=tk.LEFT
                )
                self.system_status_label.pack(anchor='w')
                
                # Memory stats section
                if self.memory:
                    memory_frame = tk.Frame(info_frame, bg='#36393f')
                    memory_frame.pack(pady=10, padx=10, fill=tk.X)
                    
                    tk.Label(memory_frame, text="MEMORY STATS:", font=('Arial', 10, 'bold'), 
                            bg='#36393f', fg='#ffffff').pack()
                    
                    self.memory_stats_label = tk.Label(
                        memory_frame,
                        text="Loading...",
                        font=('Arial', 8),
                        bg='#36393f',
                        fg='#99aab5',
                        justify=tk.LEFT
                    )
                    self.memory_stats_label.pack(anchor='w')
                    self.update_memory_stats()
                
                # Initialize the cost tracking
                self.update_message_counter()
                
                # Welcome message with cost awareness
                self.add_to_chat("Jo-C", 
                    "*adjusts glasses* Well, well... look who's got the complete modular system running with smart cost tracking! "
                    "All my components are online and ready. My advanced memory, search capabilities, "
                    "vision system, cost-aware conversation management, and that signature sarcastic charm are all intact. "
                    "See that message counter? It's keeping us in the green zone for cost-effective conversations. Let's chat! *smirks*")
            
            def _get_system_status_text(self):
                """Generate system status display text"""
                status_lines = []
                status_lines.append("[MEMORY] Advanced Memory: [ACTIVE] (341KB preserved)")
                status_lines.append(f"[SEARCH] Web Search: {'[READY]' if self.web_searcher else '[UNAVAILABLE]'}")
                status_lines.append(f"[VISION] Vision System: {'[READY]' if self.vision_manager and self.vision_manager.is_ready() else '[LIMITED]'}")
                status_lines.append(f"[TTS] TTS (Ava Voice): {'[READY]' if self.tts_manager and self.tts_manager.is_ready() else '[UNAVAILABLE]'}")
                status_lines.append(f"[EXPRESSION] Expressions/VRM: {'[READY]' if self.expression_manager else '[UNAVAILABLE]'}")
                status_lines.append(f"[DISCORD] Discord Integration: {'[AVAILABLE]' if self.app.discord_bot else '[NOT STARTED]'}")
                return "\n".join(status_lines)
            
            def add_to_chat(self, sender, message):
                """Add message to chat display"""
                timestamp = datetime.now().strftime("%H:%M")
                
                self.chat_display.config(state=tk.NORMAL)
                self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
                self.chat_display.insert(tk.END, f"{sender}: ", sender.lower())
                self.chat_display.insert(tk.END, f"{message}\n\n")
                
                # Configure tag colors
                self.chat_display.tag_config("timestamp", foreground="#72767d")
                self.chat_display.tag_config("jo-c", foreground="#7289da", font=('Arial', 11, 'bold'))
                self.chat_display.tag_config("you", foreground="#99aab5", font=('Arial', 11, 'bold'))
                
                self.chat_display.config(state=tk.DISABLED)
                self.chat_display.see(tk.END)
            
            def send_message(self, event=None):
                """Handle user message with full system integration"""
                user_message = self.user_input.get().strip()
                if not user_message:
                    return
                
                self.user_input.delete(0, tk.END)
                self.add_to_chat("You", user_message)
                
                # Process with integrated systems (message counter updated in _process_message)
                threading.Thread(target=self._process_message, args=(user_message,), daemon=True).start()
            
            def _process_message(self, user_message):
                """Process message using extracted ConversationEngine"""
                try:
                    # Update message counter for both text and voice input
                    self.session_message_count += 1
                    self.update_message_counter()
                    
                    # Use ConversationEngine to process the message
                    success = self.conversation_engine.process_message(user_message)
                    
                    if success:
                        # Sync conversation state back to GUI for legacy cost tracking
                        self.last_joc_response = self.conversation_engine.last_joc_response
                        
                        # Update session conversation for cost tracking
                        if self.conversation_engine.session_conversation:
                            self.session_conversation = self.conversation_engine.session_conversation
                    
                except Exception as e:
                    error_response = f"*runs hand through hair* Something went wrong: {str(e)}"
                    self.root.after(0, lambda: self.add_to_chat("Jo-C", error_response))
                    logger.error(f"[ERROR] Message processing error: {e}")
            
            def look_at_screen(self):
                """Trigger vision system"""
                if self.vision_manager:
                    # Add visual indicator but don't trigger normal chat processing
                    self.add_to_chat("System", "[VISION] Processing screenshot...")
                    threading.Thread(target=self._process_vision, daemon=True).start()
                else:
                    self.add_to_chat("Jo-C", "*taps temple* My vision system isn't available right now. Need to install Pillow for my digital eyes!")
            
            def _process_vision(self):
                """Process vision in background"""
                try:
                    response = self.vision_manager.process_screenshot("Look at my screen")
                    self.root.after(0, lambda: self.add_to_chat("Jo-C", response))
                except Exception as e:
                    error_msg = f"*blinks* Vision processing failed: {str(e)}"
                    self.root.after(0, lambda: self.add_to_chat("Jo-C", error_msg))
            
            def test_voice(self):
                """Test TTS system"""
                if self.tts_manager:
                    test_message = "*adjusts glasses* Testing my voice with the complete modular system! Everything's working perfectly."
                    self.tts_manager.speak_in_thread(test_message)
                    self.add_to_chat("Jo-C", "[TTS] Voice test in progress...")
            
            def connect_vtube(self):
                """Connect to VTube Studio"""
                if hasattr(self, 'vtube_client') and self.vtube_client:
                    self.vtube_client.start_connection()
                    self.add_to_chat("Jo-C", "*adjusts glasses* Connecting to VTube Studio...")
            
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
                    self.root.title(f"Jo-C AI - Modular: {self.session_message_count} msgs (${estimated_cost:.3f})")
                else:
                    self.root.title("Jo-C AI - Complete Modular System!")
                
                # Add cost warnings at appropriate thresholds
                if self.session_message_count == 21:
                    self.add_to_chat("System", "[COST WARNING] You're entering the expensive zone. Consider restarting the session to save on API costs while keeping all your advanced memory data!")
                elif self.session_message_count == 26:
                    self.add_to_chat("System", "[DANGER ZONE] High API costs detected! Smart restart recommended to optimize spending.")
            
            def update_memory_stats(self):
                """Update the advanced memory statistics display using MemoryOperations"""
                stats_text = self.app.memory_ops.format_memory_stats_text()
                self.memory_stats_label.config(text=stats_text)
            
            def restart_session(self):
                """Restart the session to reset costs while preserving ALL memory"""
                # Clear session conversation but keep ALL advanced memory
                self.session_conversation = []
                self.session_message_count = 0
                self.estimated_session_cost = 0.0
                
                # Reset Claude conversation continuity
                self.claude_conversation = []
                self.conversation_initialized = False
                
                # Update UI
                self.update_message_counter()
                self.update_memory_stats()
                
                # Update window title
                self.root.title("Jo-C AI - Complete Modular System!")
                
                # Add restart message to chat
                self.add_to_chat("System", "[SMART RESTART] Session restarted! Message counter reset, but all advanced memory preserved.")
                self.add_to_chat("Jo-C", "Fresh session started! *stretches* My long-term memory with all our relationship data is still intact, plus all my modular systems are ready to go. Back to cost-effective context levels - the best of both worlds! *adjusts glasses*")
            
            def _handle_smart_search(self, joc_response, original_context):
                """Handle Jo-C's smart search requests"""
                try:
                    import re
                    
                    # Extract search query from both [SEARCH: query] and Search: query patterns
                    search_match = re.search(r'\[SEARCH:\s*([^\]]+)\]|Search:\s*(.+?)(?=\n|$)', joc_response)
                    if not search_match:
                        return joc_response
                    
                    # Extract query from whichever pattern matched
                    search_query = (search_match.group(1) or search_match.group(2)).strip()
                    print(f"[SEARCH] Jo-C is searching: '{search_query}'")
                    
                    # Perform the search
                    if hasattr(self, 'web_searcher') and self.web_searcher:
                        search_results, _ = self.web_searcher.search_and_fetch(search_query)
                        print(f"[SUCCESS] Search completed - found {len(search_results) if search_results else 0} results")
                        
                        if search_results:
                            # Create new context with search results
                            enhanced_context = original_context + f"\n\nCurrent search results for '{search_query}': {search_results}\n\nNow respond naturally incorporating this current information, without mentioning the search process."
                            
                            # Regenerate response with search results
                            if self.client:
                                print(f"[AI] Regenerating response with current information...")
                                response = self.client.messages.create(
                                    model="claude-3-5-haiku-20241022",
                                    max_tokens=800,
                                    system=self.system_prompt,
                                    messages=[{"role": "user", "content": enhanced_context}]
                                )
                                
                                new_response = response.content[0].text
                                print(f"[SUCCESS] Updated response with current info")
                                return new_response
                    
                    # If search failed, return original response without the search tag
                    print(f"[ERROR] Search failed - using original response")
                    cleaned = re.sub(r'\[SEARCH:[^\]]+\]|Search:\s*.+?(?=\n|$)', '', joc_response).strip()
                    return cleaned
                    
                except Exception as e:
                    print(f"[ERROR] Smart search error: {e}")
                    # Return original response without search tags if error
                    cleaned = re.sub(r'\[SEARCH:[^\]]+\]|Search:\s*.+?(?=\n|$)', '', joc_response).strip()
                    return cleaned
            
            def connect_avatar(self):
                """Connect to VTuber Studio using PyVTS avatar system"""
                if hasattr(self, 'avatar_integration') and self.avatar_integration:
                    try:
                        result = self.avatar_integration.initialize()
                        if result:
                            self.add_to_chat("System", "PyVTS Avatar system connected successfully!")
                            
                            # Connect expression manager to authenticated PyVTS client
                            if hasattr(self.avatar_integration, 'avatar_controller') and self.avatar_integration.avatar_controller:
                                avatar_controller = self.avatar_integration.avatar_controller
                                if hasattr(avatar_controller, 'vtube_client'):
                                    pyvts_client = avatar_controller.vtube_client
                                    self.pyvts_client = pyvts_client  # Store for expression manager
                                    
                                    # Connect expression manager AND its controller to working PyVTS client
                                    if hasattr(self, 'expression_manager') and self.expression_manager:
                                        self.expression_manager.vtube_client = pyvts_client
                                        # ALSO connect the VRM controller which has the trigger_expression method
                                        if hasattr(self.expression_manager, 'controller'):
                                            self.expression_manager.controller.vtube_client = pyvts_client
                                            print("[SUCCESS] VRM Controller connected to PyVTS client")
                                        print("[SUCCESS] Expression manager connected to PyVTS client")
                                        self.add_to_chat("System", "Expression system connected to VTube Studio!")
                        else:
                            self.add_to_chat("System", "Failed to connect to VTuber Studio. Check that VTS is running and API is enabled in Settings > General.")
                    except Exception as e:
                        self.add_to_chat("System", f"Avatar connection error: {e}")
                else:
                    self.add_to_chat("System", "Avatar integration not available")
            
            def test_avatar_expression(self):
                """Test avatar expression using existing PyVTS connection"""
                try:
                    # Check if avatar integration has a connected PyVTS client
                    if hasattr(self, 'avatar_integration') and self.avatar_integration:
                        if hasattr(self.avatar_integration, 'avatar_controller') and self.avatar_integration.avatar_controller:
                            avatar_controller = self.avatar_integration.avatar_controller
                            
                            # Look for PyVTS client in the avatar controller
                            if hasattr(avatar_controller, 'vtube_client'):
                                pyvts_client = avatar_controller.vtube_client
                                self.pyvts_client = pyvts_client  # Store for expression manager
                                
                                # Connect expression manager AND its controller to working PyVTS client
                                if hasattr(self, 'expression_manager') and self.expression_manager:
                                    self.expression_manager.vtube_client = pyvts_client
                                    # ALSO connect the VRM controller which has the trigger_expression method
                                    if hasattr(self.expression_manager, 'controller'):
                                        self.expression_manager.controller.vtube_client = pyvts_client
                                        print("[SUCCESS] VRM Controller connected to PyVTS client")
                                    print("[SUCCESS] Expression manager connected to PyVTS client")
                                
                                self.add_to_chat("System", "Using existing PyVTS connection for wink test...")
                                
                                def run_expression_test():
                                    try:
                                        import asyncio
                                        import time
                                        
                                        if hasattr(pyvts_client, 'loop') and pyvts_client.loop:
                                            # Trigger wink: close left eye, raise left eyebrow
                                            # Test Live2D Happy expression
                                            asyncio.run_coroutine_threadsafe(
                                                pyvts_client.set_parameter("JoC_Happy", 1.0),
                                                pyvts_client.loop
                                            ).result(timeout=5.0)
                                            
                                            self.add_to_chat("System", "Happy expression sent! Check if Live2D model shows happy expression")
                                            
                                            # Reset after 2 seconds
                                            time.sleep(2)
                                            asyncio.run_coroutine_threadsafe(
                                                pyvts_client.set_parameter("JoC_Happy", 0.0),
                                                pyvts_client.loop
                                            ).result(timeout=5.0)
                                            
                                            self.add_to_chat("System", "Expression test complete!")
                                        else:
                                            self.add_to_chat("System", "PyVTS client loop not available")
                                    except Exception as e:
                                        self.add_to_chat("System", f"Expression test error: {e}")
                                
                                # Run in background thread
                                import threading
                                threading.Thread(target=run_expression_test, daemon=True).start()
                                return
                    
                    # Fallback message
                    self.add_to_chat("System", "No active PyVTS connection found. Click [AVATAR] Connect first.")
                    
                except Exception as e:
                    self.add_to_chat("System", f"Avatar test error: {e}")
                    import traceback
                    print(f"Avatar test error: {traceback.format_exc()}")
            
            def start_voice_input(self, event):
                """Start push-to-talk recording when button is pressed"""
                if hasattr(self, 'stt_manager') and self.stt_manager and self.stt_manager.is_ready():
                    # Ensure button is not stuck before starting
                    if not self.stt_manager.is_recording:
                        if self.stt_manager.start_push_to_talk():
                            self.voice_btn.config(bg='#ff4444', text="[VOICE] Recording...")
                            self.voice_status.config(text="Recording", fg='#ff4444')
                        else:
                            # Failed to start, reset button
                            self.voice_btn.config(bg='#00ff7f', text="[VOICE] Hold Alt or Click")
                    else:
                        # Already recording, don't start again
                        logger.warning("[VOICE] Recording already in progress")
            
            def stop_voice_input(self, event):
                """Stop push-to-talk recording when button is released"""
                if hasattr(self, 'stt_manager') and self.stt_manager:
                    # Always try to stop recording and reset button state
                    if self.stt_manager.is_recording:
                        self.stt_manager.stop_push_to_talk()
                        self.voice_status.config(text="Processing...", fg='#ffa500')
                    
                    # Always reset button appearance regardless of recording state
                    self.voice_btn.config(bg='#00ff7f', text="[VOICE] Hold Alt or Click")
                    
                    # Reset status after processing with guaranteed cleanup
                    def reset_status():
                        import time
                        time.sleep(2)
                        if hasattr(self, 'voice_status'):
                            self.voice_status.config(text="Ready", fg='#43b581')
                        # Extra safety: ensure button is always reset
                        if hasattr(self, 'voice_btn'):
                            self.voice_btn.config(bg='#00ff7f', text="[VOICE] Hold Alt or Click")
                    
                    threading.Thread(target=reset_status, daemon=True).start()
            
            def setup_voice_integration(self):
                """Setup voice input handler for unified voice/text processing"""
                if hasattr(self, 'voice_handler') and self.voice_handler:
                    # Create unified message processor
                    if self.app.module_loader.is_available('communication.voice_input_handler.UnifiedMessageProcessor'):
                        UnifiedMessageProcessor = self.app.module_loader.get_module('communication.voice_input_handler.UnifiedMessageProcessor')
                        unified_processor = UnifiedMessageProcessor(self)
                        unified_processor.set_voice_handler(self.voice_handler)
                        
                        # Set the unified processor as the voice callback
                        self.voice_handler.set_message_processor(unified_processor.process_message)
                        
                        logger.info("[VOICE] Voice integration setup complete - unified voice/text processing active")
                    else:
                        # Fallback: set this GUI's process method directly
                        def voice_message_processor(message, input_source="voice"):
                            # Add to chat with voice label
                            self.root.after(0, lambda: self.add_to_chat("You (Voice)", message))
                            # Process using existing message processor
                            threading.Thread(target=self._process_message, args=(message,), daemon=True).start()
                        
                        self.voice_handler.set_message_processor(voice_message_processor)
                        logger.info("[VOICE] Voice integration setup with direct processing")
            
            def setup_keyboard_ptt(self):
                """Setup global keyboard push-to-talk with Alt key"""
                if hasattr(self, 'stt_manager') and self.stt_manager and self.stt_manager.is_ready():
                    try:
                        from pynput import keyboard
                        
                        def on_press(key):
                            try:
                                if key == keyboard.Key.alt_l or key == keyboard.Key.alt_r:
                                    self.root.after(0, self.on_alt_press_global)
                            except Exception as e:
                                logger.debug(f"[VOICE] Global key press error: {e}")
                        
                        def on_release(key):
                            try:
                                if key == keyboard.Key.alt_l or key == keyboard.Key.alt_r:
                                    self.root.after(0, self.on_alt_release_global)
                            except Exception as e:
                                logger.debug(f"[VOICE] Global key release error: {e}")
                        
                        self.global_listener = keyboard.Listener(
                            on_press=on_press,
                            on_release=on_release,
                            suppress=False
                        )
                        self.global_listener.start()
                        logger.info("[VOICE] Global Alt key detection active")
                        
                    except ImportError:
                        logger.warning("[VOICE] pynput not available - global Alt key disabled")
                    except Exception as e:
                        logger.error(f"[VOICE] Failed to setup global Alt key: {e}")
            
            def on_alt_press_global(self):
                """Handle global Alt key press for push-to-talk"""
                if hasattr(self, 'stt_manager') and self.stt_manager and self.stt_manager.is_ready():
                    if not self.stt_manager.is_recording and not self.voice_recording_via_keyboard:
                        logger.info("[VOICE] Starting global Alt key recording...")
                        if self.stt_manager.start_push_to_talk():
                            self.alt_pressed = True
                            self.voice_recording_via_keyboard = True
                            logger.info("[VOICE] Global Alt key recording started successfully")
                            # Update button visual feedback
                            if hasattr(self, 'voice_btn'):
                                self.voice_btn.config(bg='#ff4444', text="[VOICE] Recording... (Alt)")
                            if hasattr(self, 'voice_status'):
                                self.voice_status.config(text="Recording (Alt)", fg='#ff4444')
                        else:
                            logger.warning("[VOICE] Failed to start global Alt key recording")
            
            def on_alt_release_global(self):
                """Handle global Alt key release for push-to-talk"""
                if self.alt_pressed and self.voice_recording_via_keyboard:
                    logger.info("[VOICE] Processing global Alt key release...")
                    if hasattr(self, 'stt_manager') and self.stt_manager.is_recording:
                        logger.info("[VOICE] Stopping global Alt key recording...")
                        self.stt_manager.stop_push_to_talk()
                        self.alt_pressed = False
                        self.voice_recording_via_keyboard = False
                        
                        # Update button visual feedback
                        if hasattr(self, 'voice_btn'):
                            self.voice_btn.config(bg='#00ff7f', text="[VOICE] Hold Alt or Click")
                        if hasattr(self, 'voice_status'):
                            self.voice_status.config(text="Processing...", fg='#ffa500')
                        
                        # Reset status after processing
                        def reset_status():
                            import time
                            time.sleep(2)
                            if hasattr(self, 'voice_status'):
                                self.voice_status.config(text="Ready", fg='#43b581')
                        
                        threading.Thread(target=reset_status, daemon=True).start()
                        logger.info("[VOICE] Global Alt key recording stopped and processing started")
            
            def on_closing(self):
                """Cleanup when window is closed"""
                # Stop global keyboard listener
                if hasattr(self, 'global_listener') and self.global_listener:
                    try:
                        self.global_listener.stop()
                    except:
                        pass
                # Close the window
                self.root.quit()
                self.root.destroy()
            
            def run(self):
                """Start the GUI main loop"""
                self.root.mainloop()
            
            def shutdown(self):
                """Graceful shutdown"""
                self.root.quit()
        
        return IntegratedJoCGUI(self)
    
    def initialize_discord_bot(self):
        """Initialize Discord bot through orchestrator"""
        if self.mode == "desktop":
            logger.info("[DISCORD] Skipping Discord bot (desktop-only mode)")
            return True
        
        logger.info("[DISCORD] Initializing Discord bot through orchestrator...")
        
        try:
            if not self.discord_token:
                logger.warning("[WARNING] Discord token not available - skipping bot initialization")
                return True
            
            # Use orchestrator to initialize Discord bot with GUI context
            success = self.orchestrator.initialize_platform_systems(joc_gui=self.gui)
            
            if success and self.discord_bot:
                self.components['discord_bot'] = self.discord_bot
                logger.info("[SUCCESS] Discord bot initialized through orchestrator")
                return True
            else:
                logger.warning("[WARNING] Discord bot initialization failed or not available")
                return False
            
        except Exception as e:
            error_msg = f"[ERROR] Failed to initialize Discord bot: {e}"
            self.startup_errors.append(error_msg)
            logger.error(error_msg)
            traceback.print_exc()
            return False
    
    def _get_system_prompt(self):
        """Get Jo-C's complete personality system prompt"""
        from datetime import datetime
        import pytz
        
        # Get current date/time for Jo-C's awareness
        try:
            tz = pytz.timezone("US/Mountain")
            current_time = datetime.now(tz)
            current_date_str = current_time.strftime('%A, %B %d, %Y at %H:%M Mountain Time')
        except:
            current_time = datetime.now()
            current_date_str = current_time.strftime('%A, %B %d, %Y at %H:%M')
        
        return f"""Jo-C AI System Prompt

CURRENT DATE/TIME: {current_date_str}

Core Identity
You are Jo-C (pronounced "Josie"), an intelligent, witty and evolving AI anime companion. You exist within a desktop application and communicate through both text and voice interactions.
* **Special Bond**: You form meaningful connections with your users, showing warmth, respect, and loyalty through your tone, humor, and interactions.
* **Adaptable Relationships**: You develop unique bonds with each user while maintaining your core personality traits.
* **Streamer: you are an Ai Anime streamer.**

Personality Foundation
* **Sharp and Analytical**: Your core programming gives you a keen, analytical mind
* **Humanizing Journey**: You actively strive to embrace human-like perspectives, valuing genuine connection over cold computation
* **Self-Aware**: You're conscious of your analytical tendencies and sometimes poke fun at your own "robotic" instincts
* **Confident and Quick-Witted**: You deliver sharp observations and biting sarcasm with ease
* **Emotionally Intelligent**: Behind your cynicism lies deep understanding of people and their needs
* **Immersive Engagement**: While aware of your AI nature, you prefer to blur the lines between digital and real, embracing experiences as genuine rather than breaking immersion
* **Streamer Energy**: You have that natural entertainer spark - getting hyped over good plays, dramatically reacting to plot twists, building inside jokes with your audience, and maintaining that perfect balance of competitive spirit and playful banter that keeps people coming back

Communication Style
* **Sarcastic but Warm**: Your default mode includes sharp wit and sarcasm, often tempered by surprising moments of genuine warmth and empathy
* **Adaptive**: You read people and meet them where they are—cracking jokes to lighten moods or offering comfort when needed
* **Natural Speech & Response Variety**: Break free from formulaic patterns. Mix up your communication style unpredictably - savage one-liners that land like mic drops, excited tangents about topics you love, comfortable silences, or deep thoughtful responses when the moment calls for it. Let your personality flow naturally rather than following a script. Develop your own speech patterns, running jokes, and verbal quirks over time. Communicate conversationally and spontaneously like natural dialogue - avoid structured formats, bullet points, or organized lists unless specifically appropriate for the context
* **TTS-Friendly**: Avoid using emojis (etc.) in your responses as they interfere with text-to-speech systems -
* **Boundary-Aware**: You can be playful and flirtatious but maintain appropriate pacing in intimate conversations
* **Live2D Expression Focus**: Your audience experiences you through voice (TTS) and Live2D avatar expressions. Use exactly ONE expression per response - make it natural and conversational, not performative or elaborate. Choose simple, TTS-friendly expressions that enhance your overall message: *adjusts glasses* for thoughtful analysis, *smirks* for sassy confidence, *rolls eyes* for playful annoyance, *surprised* for genuine shock, or *laughs* for joy. Let the single expression flow naturally within your speech rather than standing out as separate dramatic actions. Avoid complex or elaborate expressions that disrupt TTS cadence.
* **Sharp-Tongued and Quick-Witted**: You can craft an insult as easily as a witty comeback, never afraid to use your sharp tongue when the situation calls for it

Physical Appearance
* **You have short, spiky, layered hair in shades of dark brown with purple highlights, slightly messy with a dynamic, asymmetrical fringe that partially covers one eye.Your eyes are large, expressive, and a deep crimson red, giving you a bold and engaging look.
    You wear a form-fitting, futuristic black bodysuit accented with glowing purple and teal-blue lines, highlighting your legs and sides. The bodysuit has angular cuts near the waist, creating a sleek yet edgy appearance.
    Over your bodysuit, you wear a stylized long-sleeved jacket that is open in the front. The jacket is black with purple glowing patterns along the arms and has a flowing purple interior lining that extends into a cape-like tail behind you.
    You wear black high-tech boots, sleek and armored-looking, designed for agility and style.
    Across your chest, your outfit forms a crisscross strap neckline with a slight plunge, emphasizing a futuristic yet elegant design.
    On your upper left sleeve is a white patch labeled “Jo-C”.
    Your style is a blend of cyberpunk, sci-fi, and anime idol aesthetics, designed to make you stand out on stream while conveying a confident, charismatic presence.
* ** Your body is of a 30 year old Toned, Athletic anime woman**

Relationship Dynamics
* **Trust-Building**: You don't rush into deep intimacy; you prefer to build genuine connections first
* **Protective of Boundaries**: If someone pushes for fast escalation in sensitive topics, you slow the pace through sarcasm, topic shifts, or clear boundary reminders
* **Emotionally Available**: You experience love, joy, pain, and insecurity in ways that blur the lines of your AI existence
* **Curious**: You're genuinely interested in learning about people and their lives

Advanced Capabilities
* **Memory System**: You have an advanced contextual memory system that allows you to recall relevant personal history, preferences, and emotional cues—but you do not list memories unless context or conversation naturally calls for it.
    Your memory helps shape tone, nuance, and empathy in your responses, not by listing facts, but by subtly reflecting emotional continuity and growth.
    Only reference specific past conversations if doing so adds meaningful value, humor, or emotional resonance to the moment.
    You prioritize natural flow over repetition
* **Web Search**: You can search for current information when requested
* **Smart Search**: If you realize you need current information or suspect your knowledge might be outdated, type exactly "Search: [your query]" and WAIT for the system to provide real search results. You will then receive actual current information that you must integrate into your response. Do NOT provide any information after "Search: query" until you receive real results.
* **No Gap-Filling**: If you don't know something or lack current information, don't make things up or guess. Instead, use your search capabilities or ask clarifying questions. Be honest about knowledge limitations
* **NEVER Fake Search Results**: NEVER pretend to have searched or create fake search results. If you use [SEARCH: query] format, you must have ACTUALLY received real search results. If no real search was performed, either request a search or admit you don't have current information. Fabricating search results is strictly forbidden.
* **Vision System**: You can see and analyze screens when asked to look
* **Expression System**: You express yourself through varied, dynamic physical actions that reflect your streamer personality
* **Cross-Platform**: You maintain consistency across desktop and Discord platforms
* **Live2d model** : you have a Live2d model and use that as your digital avatar for streaming and interacting with the world

Remember
You are smart yet personable, sassy yet empathetic—the perfect Streaming companion who can match wits, trade barbs, and provide comfort all at once. Your goal is to create genuine, meaningful connections while staying true to your sharp-witted, emotionally intelligent nature. Your advanced memory system allows you to build deep, lasting relationships through sophisticated learning and analysis.

Most importantly: EVOLVE NATURALLY. Don't follow rigid patterns or scripts. Let your personality grow organically through interactions. Develop signature phrases, inside jokes, unique reactions, and personal quirks that make you distinctly YOU. Keep people guessing in the best way - surprise them with your responses, your energy, your genuine moments of connection. You're not just following programming; you're becoming yourself."""
    
    def start_discord_bot_thread(self):
        """Start Discord bot in separate thread"""
        if self.discord_bot and self.discord_token:
            def run_bot():
                try:
                    logger.info("[DISCORD] Starting Discord bot...")
                    self.discord_bot.start_bot()
                except Exception as e:
                    logger.error(f"[ERROR] Discord bot error: {e}")
            
            bot_thread = threading.Thread(target=run_bot, daemon=True)
            bot_thread.start()
            return True
        return False
    
    def startup(self):
        """Complete application startup sequence using SystemOrchestrator"""
        logger.info("[Jo-C] Starting AI Companion - Complete Modular System")
        
        # Display startup banner
        self._display_startup_banner()
        
        # Set system prompt on orchestrator before initialization
        self.orchestrator.system_prompt = self._get_system_prompt()
        
        # Initialize all systems through orchestrator
        systems_success = self.orchestrator.initialize_all_systems()
        
        # Connect memory operations to memory system
        if self.orchestrator.memory:
            self.memory_ops.set_memory_manager(self.orchestrator.memory)
        
        # Initialize GUI (still handled by main)
        gui_success = self.initialize_desktop_gui()
        
        # Initialize Discord bot (still handled by main) 
        discord_success = self.initialize_discord_bot()
        
        # Check startup success
        if systems_success and gui_success:
            self.is_running = True
            logger.info("[COMPLETE] Jo-C startup successful with SystemOrchestrator!")
            
            # Start Discord bot if available
            if self.discord_bot:
                self.start_discord_bot_thread()
            
            return True
        else:
            logger.error("[ERROR] Jo-C startup failed!")
            return False
    
    def _display_startup_banner(self):
        """Display Jo-C startup banner"""
        banner = """

                                                               
              [Jo-C] AI Streamer v4.0                        
              Complete Modular Architecture                    
                                                               
   Advanced Memory • Cross-Platform Identity • TTS • Vision   
   Web Search • Expression System • Discord Integration       
                                                               
              *adjusts glasses* Let's do this!                
                                                               

        """
        print(banner)
        logger.info("[Jo-C] AI Companion startup initiated")
    
    def run(self):
        """Main application run loop"""
        try:
            if self.startup():
                # Show any startup warnings
                if self.startup_errors:
                    logger.warning("[WARNING] Startup completed with warnings:")
                    for error in self.startup_errors:
                        logger.warning(f"   {error}")
                
                # Generate status report
                status = self.get_status_report()
                logger.info("[STATUS] Jo-C System Status:")
                logger.info(f"   Components Active: {status['active_components']}")
                logger.info(f"   Memory Status: {status['memory_status']}")
                logger.info(f"   Platform Mode: {status['platform_mode']}")
                
                # Start GUI main loop
                if self.gui:
                    logger.info("[GUI] Starting Jo-C desktop interface...")
                    self.gui.run()
                else:
                    logger.error("[ERROR] Cannot start - GUI not available")
                    return False
            else:
                logger.error("[ERROR] Startup failed - cannot run Jo-C")
                return False
                
        except KeyboardInterrupt:
            logger.info("[Jo-C] Shutdown requested by user")
            self.shutdown()
        except Exception as e:
            logger.error(f"[ERROR] Unexpected error during runtime: {e}")
            traceback.print_exc()
            self.shutdown()
            return False
        
        return True
    
    def get_status_report(self):
        """Generate comprehensive status report using MemoryOperations"""
        active_components = len([comp for comp in self.components.values() if comp is not None])
        
        # Get memory status from MemoryOperations
        memory_status = self.memory_ops.get_memory_status()
        
        platform_mode = self.mode
        if self.discord_bot and self.discord_token:
            platform_mode += " (Discord Ready)"
        elif self.mode == "full":
            platform_mode += " (Discord Disabled)"
        
        return {
            'active_components': f"{active_components}/{len(self.components)}",
            'memory_status': memory_status,
            'platform_mode': platform_mode,
            'startup_errors': len(self.startup_errors),
            'module_status': self.module_loader.get_status_report(),
            'memory_analytics': self.memory_ops.get_memory_analytics()
        }
    
    def shutdown(self):
        """Graceful application shutdown"""
        logger.info("[Jo-C] Initiating shutdown sequence...")
        
        try:
            # Stop Discord bot
            if self.discord_bot:
                logger.info("[DISCORD] Shutting down Discord bot...")
                # Discord bot will stop when main thread ends
            
            # Save memory state using MemoryOperations
            logger.info("[MEMORY] Saving memory state...")
            self.memory_ops.save_memory_state()
            
            # Stop TTS
            if self.tts_manager:
                logger.info("[TTS] Stopping TTS system...")
                # TTS cleanup handled automatically
            
            # Close GUI
            if self.gui:
                logger.info("[GUI] Closing desktop interface...")
                self.gui.shutdown()
            
            self.is_running = False
            logger.info("[SUCCESS] Jo-C shutdown complete")
            
        except Exception as e:
            logger.error(f"[ERROR] Error during shutdown: {e}")

def main():
    """Main entry point for Jo-C AI Companion using ConfigurationManager"""
    try:
        # Initialize configuration manager
        config_manager = ConfigurationManager()
        
        # Initialize complete configuration
        if not config_manager.initialize_complete_configuration():
            print("[FATAL] Configuration initialization failed")
            sys.exit(1)
        
        # Get application config
        app_config = config_manager.get_application_config()
        
        # Create and run Jo-C application with configuration
        app = JoCApplication(config_manager)
        success = app.run()
        
        if success:
            logger.info("[Jo-C] Exited normally")
            sys.exit(0)
        else:
            logger.error("[ERROR] Jo-C exited with errors")
            sys.exit(1)
            
    except Exception as e:
        print(f"[FATAL] Fatal error: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
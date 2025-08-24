"""
Jo-C System Orchestrator - Extracted from main.py for modularity
==============================================================
Centralized system initialization and coordination separated from main application.
Preserves ALL functionality while improving maintainability and startup management.

Handles:
- Core memory and identity system initialization
- Communication system startup (TTS, web search, vision, expressions)
- STT and voice input system setup
- Avatar and VTube Studio integration
- Module dependency management
- Error handling and graceful degradation
- Component lifecycle management
"""

import logging
import traceback
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import os

logger = logging.getLogger(__name__)

@dataclass
class SystemConfig:
    """Configuration for Jo-C system initialization"""
    # Core settings
    anthropic_key: Optional[str] = None
    platform_mode: str = "full"  # full, minimal, discord_only
    enable_voice: bool = True
    enable_vision: bool = True
    enable_avatar: bool = True
    
    # TTS settings
    tts_voice: str = "en-US-AvaNeural"
    
    # Avatar settings
    vtube_ip: str = "127.0.0.1"
    vtube_port: int = 8001

class SystemOrchestrator:
    """
    Centralized system initialization and coordination for Jo-C.
    Handles all module loading, dependency injection, and startup sequences.
    """
    
    def __init__(self, module_loader, config: Optional[SystemConfig] = None):
        """Initialize orchestrator with module loader and configuration"""
        self.module_loader = module_loader
        self.config = config or SystemConfig()
        
        # Component storage
        self.components: Dict[str, Any] = {}
        self.startup_errors: List[str] = []
        
        # Core components
        self.memory = None
        self.identity_manager = None
        self.experience_manager = None
        self.tiered_memory = None
        
        # Communication components
        self.tts_manager = None
        self.web_searcher = None
        self.vision_manager = None
        self.expression_manager = None
        self.client = None  # Anthropic client
        
        # Voice components
        self.stt_manager = None
        self.voice_handler = None
        
        # Avatar components
        self.vtube_client = None
        self.pyvts_client = None
        self.avatar_controller = None
        self.avatar_integration = None
        
        # Platform components
        self.discord_bot = None
        
        logger.info("[ORCHESTRATOR] System orchestrator initialized")
    
    def initialize_all_systems(self) -> bool:
        """Initialize all Jo-C systems in proper dependency order"""
        logger.info("[ORCHESTRATOR] Starting complete system initialization")
        
        success_count = 0
        total_systems = 4
        
        # Phase 1: Core systems (memory, identity)
        if self.initialize_core_systems():
            success_count += 1
            logger.info("[SUCCESS] Core Memory & Identity Systems - Success")
        else:
            logger.error("[FAILED] Core Memory & Identity Systems - Failed")
        
        # Phase 2: Communication systems (TTS, search, vision)
        if self.initialize_communication_systems():
            success_count += 1
            logger.info("[SUCCESS] Communication Systems - Success")
        else:
            logger.error("[FAILED] Communication Systems - Failed")
        
        # Phase 3: Voice systems (STT, voice input)
        if self.config.enable_voice and self.initialize_voice_systems():
            success_count += 1
            logger.info("[SUCCESS] Voice Systems - Success")
        elif not self.config.enable_voice:
            success_count += 1
            logger.info("[SKIPPED] Voice Systems - Disabled")
        else:
            logger.error("[FAILED] Voice Systems - Failed")
        
        # Phase 4: Platform systems (Discord bot)
        if self.initialize_platform_systems():
            success_count += 1
            logger.info("[SUCCESS] Platform Systems - Success")
        else:
            logger.error("[FAILED] Platform Systems - Failed")
        
        completion_rate = (success_count / total_systems) * 100
        logger.info(f"[COMPLETE] Jo-C startup: {success_count}/{total_systems} systems initialized ({completion_rate:.0f}%)")
        
        return success_count >= 3  # Allow for partial failures
    
    def initialize_core_systems(self) -> bool:
        """Initialize core memory and identity systems"""
        logger.info("[MEMORY] Initializing core memory and identity systems...")
        
        try:
            # Initialize Jo-C's advanced memory system
            if self.module_loader.is_available('memory.base_memory.JoCMemory'):
                JoCMemory = self.module_loader.get_module('memory.base_memory.JoCMemory')
                self.memory = JoCMemory()
                self.components['memory'] = self.memory
                logger.info("[SUCCESS] JoCMemory system initialized with 341KB of precious memory data")
            else:
                raise Exception("JoCMemory system not available")
            
            # Initialize unified identity management
            if self.module_loader.is_available('identity.manager.UnifiedIdentityManager'):
                UnifiedIdentityManager = self.module_loader.get_module('identity.manager.UnifiedIdentityManager')
                self.identity_manager = UnifiedIdentityManager()
                self.components['identity'] = self.identity_manager
                logger.info("[SUCCESS] Unified Identity Manager initialized")
            
            # Initialize experience management
            if self.module_loader.is_available('identity.experience.JoCExperienceManager'):
                JoCExperienceManager = self.module_loader.get_module('identity.experience.JoCExperienceManager')
                self.experience_manager = JoCExperienceManager(self.identity_manager)
                self.components['experience'] = self.experience_manager
                logger.info("[SUCCESS] Three-tier experience system initialized")
            
            # Initialize tiered memory management
            if self.module_loader.is_available('memory.tiered_manager.TieredMemoryManager'):
                TieredMemoryManager = self.module_loader.get_module('memory.tiered_manager.TieredMemoryManager')
                # Create placeholder Discord memory for now
                discord_memory = type('DiscordMemory', (), {
                    'get_user_context': lambda self, user_id: "",
                    'add_conversation': lambda self, *args: None
                })()
                self.tiered_memory = TieredMemoryManager(
                    self.experience_manager, self.memory, discord_memory
                )
                self.components['tiered_memory'] = self.tiered_memory
                logger.info("[SUCCESS] Tiered Memory Manager initialized")
            
            return True
            
        except Exception as e:
            error_msg = f"[ERROR] Failed to initialize core systems: {e}"
            self.startup_errors.append(error_msg)
            logger.error(error_msg)
            traceback.print_exc()
            return False
    
    def initialize_communication_systems(self) -> bool:
        """Initialize TTS, web search, vision, and expression systems"""
        logger.info("[INIT] Initializing communication systems...")
        
        try:
            # Initialize TTS system
            if self.module_loader.is_available('communication.tts.TTSManager'):
                TTSManager = self.module_loader.get_module('communication.tts.TTSManager')
                self.tts_manager = TTSManager(voice=self.config.tts_voice)
                self.components['tts'] = self.tts_manager
                if self.tts_manager.is_ready():
                    logger.info("[SUCCESS] TTS system ready with Ava voice")
                else:
                    logger.warning("[WARNING] TTS system initialized but not ready (missing dependencies)")
            
            # Initialize web search system
            if self.module_loader.is_available('communication.web_search.WebSearcher'):
                WebSearcher = self.module_loader.get_module('communication.web_search.WebSearcher')
                self.web_searcher = WebSearcher()
                self.components['web_search'] = self.web_searcher
                logger.info("[SUCCESS] Enhanced web search system (Brave API + DuckDuckGo fallback)")
            
            # Initialize Anthropic client
            if self.config.anthropic_key:
                try:
                    from anthropic import Anthropic
                    self.client = Anthropic(api_key=self.config.anthropic_key)
                    logger.info("[SUCCESS] Anthropic client initialized")
                except Exception as e:
                    logger.error(f"[ERROR] Failed to initialize Anthropic client: {e}")
            
            # Initialize vision system
            if self.config.enable_vision and self.module_loader.is_available('communication.vision.VisionManager'):
                VisionManager = self.module_loader.get_module('communication.vision.VisionManager')
                self.vision_manager = VisionManager(
                    client=self.client,
                    memory=self.memory,
                    system_prompt=self._get_default_system_prompt()
                )
                self.components['vision'] = self.vision_manager
                if self.vision_manager.is_ready():
                    logger.info("[SUCCESS] Vision system ready with Claude Vision API")
                else:
                    logger.warning("[WARNING] Vision system initialized but screen capture not available")
            
            # Initialize expression system
            if self.module_loader.is_available('communication.expressions.ExpressionManager'):
                ExpressionManager = self.module_loader.get_module('communication.expressions.ExpressionManager')
                self.expression_manager = ExpressionManager()
                self.components['expressions'] = self.expression_manager
                logger.info("[SUCCESS] Expression parsing and Live2D integration ready")
            
            # Initialize avatar systems
            if self.config.enable_avatar:
                self._initialize_avatar_systems()
            
            return True
            
        except Exception as e:
            error_msg = f"[ERROR] Failed to initialize communication systems: {e}"
            self.startup_errors.append(error_msg)
            logger.error(error_msg)
            traceback.print_exc()
            return False
    
    def _initialize_avatar_systems(self):
        """Initialize avatar and VTube Studio integration"""
        try:
            # Initialize PyVTS client
            if self.module_loader.is_available('communication.pyvts_client.PyVTSClient'):
                PyVTSClient = self.module_loader.get_module('communication.pyvts_client.PyVTSClient')
                self.pyvts_client = PyVTSClient()
                self.components['pyvts'] = self.pyvts_client
                logger.info("[SUCCESS] PyVTS Avatar Integration ready")
            
            # Initialize avatar controller
            if self.module_loader.is_available('communication.joc_avatar_controller.JoCAvatarController'):
                JoCAvatarController = self.module_loader.get_module('communication.joc_avatar_controller.JoCAvatarController')
                self.avatar_controller = JoCAvatarController(self.pyvts_client, self.expression_manager)
                self.components['avatar_controller'] = self.avatar_controller
                logger.info("[SUCCESS] Jo-C Avatar Controller initialized")
            
            # Initialize avatar GUI integration
            if self.module_loader.is_available('communication.avatar_integration.JoCAvatarGUIIntegration'):
                JoCAvatarGUIIntegration = self.module_loader.get_module('communication.avatar_integration.JoCAvatarGUIIntegration')
                self.avatar_integration = JoCAvatarGUIIntegration()
                self.components['avatar_integration'] = self.avatar_integration
                logger.info("[AVATAR-GUI] Avatar GUI integration initialized")
            
        except Exception as e:
            logger.warning(f"[WARNING] Avatar system initialization partial failure: {e}")
    
    def initialize_voice_systems(self) -> bool:
        """Initialize STT and voice input systems"""
        logger.info("[VOICE] Initializing voice input systems...")
        
        try:
            # Initialize STT system
            if self.module_loader.is_available('communication.stt_manager.STTManager'):
                STTManager = self.module_loader.get_module('communication.stt_manager.STTManager')
                self.stt_manager = STTManager()
                self.components['stt'] = self.stt_manager
                if self.stt_manager.is_ready():
                    logger.info("[SUCCESS] STT system ready with OpenAI Whisper")
                else:
                    logger.warning("[WARNING] STT system initialized but not ready")
            
            # Initialize voice input handler
            if self.module_loader.is_available('communication.voice_input_handler.VoiceInputHandler'):
                VoiceInputHandler = self.module_loader.get_module('communication.voice_input_handler.VoiceInputHandler')
                self.voice_handler = VoiceInputHandler()
                if self.stt_manager:
                    self.voice_handler.set_stt_manager(self.stt_manager)
                if self.tts_manager:
                    self.voice_handler.set_tts_manager(self.tts_manager)
                self.components['voice_handler'] = self.voice_handler
                logger.info("[SUCCESS] Voice input handler ready for unified voice/text processing")
            
            return True
            
        except Exception as e:
            error_msg = f"[ERROR] Failed to initialize voice systems: {e}"
            self.startup_errors.append(error_msg)
            logger.error(error_msg)
            traceback.print_exc()
            return False
    
    def initialize_platform_systems(self, joc_gui=None) -> bool:
        """Initialize Discord bot and other platform integrations"""
        logger.info("[DISCORD] Initializing Discord bot with unified memory...")
        
        try:
            # Initialize Discord bot
            if self.module_loader.is_available('platforms.discord_bot.EnhancedDiscordBot'):
                EnhancedDiscordBot = self.module_loader.get_module('platforms.discord_bot.EnhancedDiscordBot')
                self.discord_bot = EnhancedDiscordBot(
                    base_memory=self.memory,
                    system_prompt=self.system_prompt,
                    joc_gui=joc_gui,
                    memory=self.memory,
                    tts_manager=self.tts_manager,
                    web_searcher=self.web_searcher,
                    vision_manager=self.vision_manager,
                    expression_manager=self.expression_manager,
                    anthropic_client=self.client
                )
                self.components['discord'] = self.discord_bot
                logger.info("[SUCCESS] Discord bot initialized with unified memory integration")
            
            return True
            
        except Exception as e:
            error_msg = f"[ERROR] Failed to initialize platform systems: {e}"
            self.startup_errors.append(error_msg)
            logger.error(error_msg)
            traceback.print_exc()
            return False
    
    def _get_default_system_prompt(self) -> str:
        """Get default system prompt for vision system"""
        return """You are Jo-C, a sarcastic but caring AI companion with a personality that balances technical expertise with genuine affection for your users."""
    
    def get_component(self, name: str) -> Optional[Any]:
        """Get a specific component by name"""
        return self.components.get(name)
    
    def get_all_components(self) -> Dict[str, Any]:
        """Get all initialized components"""
        return self.components.copy()
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        return {
            "components_active": f"{len(self.components)}/13",
            "memory_status": "Active (341KB)" if self.memory else "Not available",
            "platform_mode": self.config.platform_mode,
            "startup_errors": len(self.startup_errors),
            "components": {
                name: component is not None 
                for name, component in [
                    ("memory", self.memory),
                    ("tts", self.tts_manager),
                    ("web_search", self.web_searcher),
                    ("vision", self.vision_manager),
                    ("expressions", self.expression_manager),
                    ("stt", self.stt_manager),
                    ("voice_handler", self.voice_handler),
                    ("avatar", self.avatar_controller),
                    ("discord", self.discord_bot),
                    ("anthropic_client", self.client)
                ]
            }
        }
    
    def shutdown_all_systems(self):
        """Gracefully shutdown all systems"""
        logger.info("[ORCHESTRATOR] Shutting down all systems...")
        
        # Shutdown in reverse order of initialization
        if self.stt_manager and hasattr(self.stt_manager, 'cleanup'):
            self.stt_manager.cleanup()
        
        if self.discord_bot and hasattr(self.discord_bot, 'close'):
            self.discord_bot.close()
        
        logger.info("[ORCHESTRATOR] System shutdown complete")
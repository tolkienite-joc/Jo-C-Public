"""
Jo-C Configuration Manager - Extracted from main.py for modularity
===============================================================
Centralized configuration management separated from application logic.
Preserves ALL functionality while improving maintainability and configuration handling.

Handles:
- Environment variable loading and validation
- SystemConfig creation and management
- Logging configuration
- Command line argument parsing
- Configuration validation and error reporting
- Default value management
"""

import os
import logging
import argparse
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class JoCConfig:
    """Complete Jo-C application configuration"""
    # Core API settings
    anthropic_key: Optional[str] = None
    discord_token: Optional[str] = None
    
    # Application settings
    mode: str = "full"  # full, desktop, minimal
    debug: bool = False
    
    # System settings
    enable_voice: bool = True
    enable_vision: bool = True
    enable_avatar: bool = True
    
    # TTS settings
    tts_voice: str = "en-US-AvaNeural"
    
    # Avatar settings
    vtube_ip: str = "127.0.0.1"
    vtube_port: int = 8001
    
    # Validation flags
    has_anthropic_key: bool = False
    has_discord_token: bool = False
    environment_loaded: bool = False
    
    # Error tracking
    startup_errors: List[str] = None
    
    def __post_init__(self):
        if self.startup_errors is None:
            self.startup_errors = []

class ConfigurationManager:
    """
    Centralized configuration management for Jo-C.
    Handles all configuration loading, validation, and management.
    """
    
    def __init__(self):
        """Initialize configuration manager"""
        self.config = JoCConfig()
        self.env_loaded = False
        self.logging_configured = False
        
        logger.info("[CONFIG] Configuration manager initialized")
    
    def configure_logging(self, debug: bool = False) -> bool:
        """Configure application logging"""
        try:
            log_level = logging.DEBUG if debug else logging.INFO
            
            logging.basicConfig(
                level=log_level,
                format='%(asctime)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler('joc_application.log'),
                    logging.StreamHandler()
                ]
            )
            
            if debug:
                logging.getLogger().setLevel(logging.DEBUG)
                logger.debug("[CONFIG] Debug logging enabled")
            
            self.logging_configured = True
            logger.info("[CONFIG] Logging configuration complete")
            return True
            
        except Exception as e:
            print(f"[CONFIG] Error configuring logging: {e}")
            return False
    
    def parse_command_line_args(self) -> Dict[str, Any]:
        """Parse command line arguments"""
        try:
            parser = argparse.ArgumentParser(description="Jo-C AI Companion - Complete Modular System")
            parser.add_argument(
                '--mode', 
                choices=['desktop', 'full'], 
                default='full',
                help='Application mode: desktop-only or full (desktop+Discord)'
            )
            parser.add_argument(
                '--debug',
                action='store_true',
                help='Enable debug logging'
            )
            
            args = parser.parse_args()
            
            # Update config with parsed args
            self.config.mode = args.mode
            self.config.debug = args.debug
            
            logger.info(f"[CONFIG] Command line args parsed: mode={args.mode}, debug={args.debug}")
            
            return {
                'mode': args.mode,
                'debug': args.debug
            }
            
        except Exception as e:
            error_msg = f"[CONFIG] Error parsing command line arguments: {e}"
            self.config.startup_errors.append(error_msg)
            logger.error(error_msg)
            return {'mode': 'full', 'debug': False}
    
    def load_environment_variables(self) -> bool:
        """Load and validate environment variables"""
        try:
            # Import and load dotenv
            try:
                from dotenv import load_dotenv
                load_dotenv()
                logger.info("[CONFIG] Environment file loaded")
            except ImportError:
                logger.warning("[CONFIG] dotenv not available - using system environment only")
            except Exception as e:
                logger.warning(f"[CONFIG] Error loading .env file: {e}")
            
            # Load critical environment variables
            self.config.anthropic_key = os.getenv('ANTHROPIC_API_KEY')
            self.config.discord_token = os.getenv('DISCORD_BOT_TOKEN')
            
            # Update validation flags
            self.config.has_anthropic_key = bool(self.config.anthropic_key)
            self.config.has_discord_token = bool(self.config.discord_token)
            
            # Validate critical variables
            validation_results = self._validate_environment()
            
            self.env_loaded = True
            self.config.environment_loaded = True
            
            logger.info("[CONFIG] Environment variables loaded and validated")
            return validation_results['valid']
            
        except Exception as e:
            error_msg = f"[CONFIG] Error loading environment: {e}"
            self.config.startup_errors.append(error_msg)
            logger.error(error_msg)
            return False
    
    def _validate_environment(self) -> Dict[str, Any]:
        """Validate loaded environment variables"""
        validation = {
            'valid': True,
            'warnings': [],
            'errors': []
        }
        
        # Check Anthropic API key
        if not self.config.anthropic_key:
            error_msg = "[ERROR] ANTHROPIC_API_KEY not found in environment"
            validation['errors'].append(error_msg)
            self.config.startup_errors.append(error_msg)
            logger.error(error_msg)
            validation['valid'] = False
        else:
            logger.info("[CONFIG] Anthropic API key found")
        
        # Check Discord token (warning only for full mode)
        if self.config.mode == "full" and not self.config.discord_token:
            warning_msg = "[WARNING] DISCORD_BOT_TOKEN not found - Discord features will be disabled"
            validation['warnings'].append(warning_msg)
            self.config.startup_errors.append(warning_msg)
            logger.warning(warning_msg)
        elif self.config.discord_token:
            logger.info("[CONFIG] Discord bot token found")
        
        return validation
    
    def create_system_config(self):
        """Create SystemConfig for orchestrator"""
        from system.orchestrator import SystemConfig
        
        return SystemConfig(
            anthropic_key=self.config.anthropic_key,
            platform_mode=self.config.mode,
            enable_voice=self.config.enable_voice,
            enable_vision=self.config.enable_vision,
            enable_avatar=self.config.enable_avatar,
            tts_voice=self.config.tts_voice,
            vtube_ip=self.config.vtube_ip,
            vtube_port=self.config.vtube_port
        )
    
    def get_application_config(self) -> JoCConfig:
        """Get the complete application configuration"""
        return self.config
    
    def initialize_complete_configuration(self) -> bool:
        """Initialize complete configuration from all sources"""
        logger.info("[CONFIG] Starting complete configuration initialization...")
        
        success_count = 0
        total_steps = 3
        
        # Step 1: Parse command line arguments
        try:
            self.parse_command_line_args()
            success_count += 1
            logger.info("[CONFIG] [SUCCESS] Command line arguments parsed")
        except Exception as e:
            logger.error(f"[CONFIG] [FAILED] Command line parsing failed: {e}")
        
        # Step 2: Configure logging
        try:
            self.configure_logging(self.config.debug)
            success_count += 1
            logger.info("[CONFIG] [SUCCESS] Logging configured")
        except Exception as e:
            logger.error(f"[CONFIG] [FAILED] Logging configuration failed: {e}")
        
        # Step 3: Load environment variables
        try:
            if self.load_environment_variables():
                success_count += 1
                logger.info("[CONFIG] [SUCCESS] Environment variables loaded")
            else:
                logger.error("[CONFIG] [FAILED] Environment validation failed")
        except Exception as e:
            logger.error(f"[CONFIG] [FAILED] Environment loading failed: {e}")
        
        completion_rate = (success_count / total_steps) * 100
        logger.info(f"[CONFIG] Configuration complete: {success_count}/{total_steps} steps ({completion_rate:.0f}%)")
        
        return success_count >= 2  # Require at least args and logging
    
    def get_configuration_status(self) -> Dict[str, Any]:
        """Get comprehensive configuration status"""
        return {
            'environment_loaded': self.env_loaded,
            'logging_configured': self.logging_configured,
            'anthropic_key_available': self.config.has_anthropic_key,
            'discord_token_available': self.config.has_discord_token,
            'mode': self.config.mode,
            'debug_enabled': self.config.debug,
            'startup_errors': len(self.config.startup_errors),
            'voice_enabled': self.config.enable_voice,
            'vision_enabled': self.config.enable_vision,
            'avatar_enabled': self.config.enable_avatar,
            'configuration_valid': self.env_loaded and self.logging_configured and self.config.has_anthropic_key
        }
    
    def get_startup_errors(self) -> List[str]:
        """Get all startup errors encountered during configuration"""
        return self.config.startup_errors.copy()
    
    def update_configuration(self, updates: Dict[str, Any]) -> bool:
        """Update configuration with new values"""
        try:
            for key, value in updates.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                    logger.info(f"[CONFIG] Updated {key} = {value}")
                else:
                    logger.warning(f"[CONFIG] Unknown configuration key: {key}")
            
            return True
            
        except Exception as e:
            logger.error(f"[CONFIG] Error updating configuration: {e}")
            return False
    
    def save_configuration_report(self, filepath: Optional[str] = None) -> bool:
        """Save configuration status to file"""
        if not filepath:
            filepath = f"joc_config_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            import json
            
            report = {
                'timestamp': datetime.now().isoformat(),
                'configuration_status': self.get_configuration_status(),
                'startup_errors': self.get_startup_errors(),
                'config_values': {
                    'mode': self.config.mode,
                    'debug': self.config.debug,
                    'enable_voice': self.config.enable_voice,
                    'enable_vision': self.config.enable_vision,
                    'enable_avatar': self.config.enable_avatar,
                    'tts_voice': self.config.tts_voice
                }
            }
            
            with open(filepath, 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info(f"[CONFIG] Configuration report saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"[CONFIG] Error saving configuration report: {e}")
            return False
#!/usr/bin/env python3
"""
Avatar Integration Helper - Jo-C GUI Integration
==============================================
Helper functions and classes for seamlessly integrating the VTuber Studio
avatar system with Jo-C's main GUI application.

This module provides the bridge between Jo-C's existing systems and the
new avatar functionality, maintaining compatibility and ease of use.
"""

import threading
import time
import asyncio
from typing import Optional, Dict, Any, Callable
import logging

try:
    from .joc_avatar_controller import JoCAvatarController
    from .joc_expression_mapping import EmotionalState, ExpressionIntensity
except ImportError:
    # Handle imports when running as main module
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from joc_avatar_controller import JoCAvatarController
    from joc_expression_mapping import EmotionalState, ExpressionIntensity

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JoCAvatarGUIIntegration:
    """
    Avatar system integration for Jo-C's GUI application.
    
    Provides a clean interface between Jo-C's main application and the
    avatar system, handling threading, callbacks, and status management.
    """
    
    def __init__(self, gui_instance=None, host="localhost", port=8001):
        """
        Initialize avatar GUI integration.
        
        Args:
            gui_instance: Reference to Jo-C's main GUI instance
            host: VTuber Studio host
            port: VTuber Studio port
        """
        self.gui_instance = gui_instance
        self.avatar_controller: Optional[JoCAvatarController] = None
        
        # Connection settings
        self.host = host
        self.port = port
        
        # Integration settings
        self.auto_expressions = True
        self.auto_lip_sync = True
        self.idle_animations = True
        
        # Status tracking
        self.is_initialized = False
        self.connection_status = {
            'vtube_connected': False,
            'expressions_active': False,
            'lip_sync_active': False
        }
        
        # Statistics
        self.statistics = {
            'total_expressions': 0,
            'lip_sync_sessions': 0,
            'connection_attempts': 0,
            'last_expression_time': None
        }
        
        # Current state
        self.current_state = {
            'is_speaking': False,
            'current_expressions': [],
            'emotional_state': 'neutral',
            'last_activity': None
        }
        
        logger.info("[AVATAR-GUI] Avatar GUI integration initialized")
    
    def initialize(self) -> bool:
        """
        Initialize the avatar system.
        
        Returns:
            bool: True if initialization successful
        """
        try:
            logger.info("[AVATAR-GUI] Initializing avatar controller...")
            
            # Create avatar controller with simple auto-connect
            self.avatar_controller = JoCAvatarController(
                host=self.host,
                port=self.port,
                auto_connect=True
            )
            
            # Set up callbacks
            self._setup_avatar_callbacks()
            
            # Start connection in background
            self._start_connection_thread()
            
            self.is_initialized = True
            logger.info("[SUCCESS] Avatar system initialized")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Avatar initialization failed: {e}")
            return False
    
    def _setup_avatar_callbacks(self):
        """Set up avatar controller callbacks."""
        if not self.avatar_controller:
            return
        
        self.avatar_controller.on_connected = self._on_avatar_connected
        self.avatar_controller.on_disconnected = self._on_avatar_disconnected
        self.avatar_controller.on_expression_started = self._on_expression_started
        self.avatar_controller.on_expression_finished = self._on_expression_finished
        self.avatar_controller.on_speaking_started = self._on_speaking_started
        self.avatar_controller.on_speaking_stopped = self._on_speaking_stopped
        self.avatar_controller.on_error = self._on_avatar_error
    
    def _start_connection_thread(self):
        """Start avatar connection in background thread."""
        def connect_avatar():
            try:
                self.statistics['connection_attempts'] += 1
                logger.info("[AVATAR-GUI] Connection handled by simple client - no additional action needed")
                # Simple client handles connection automatically, no need to call connect()
            except Exception as e:
                logger.error(f"[ERROR] Avatar connection thread error: {e}")
        
        threading.Thread(target=connect_avatar, daemon=True).start()
    
    def _safe_gui_update(self, update_func):
        """Safely update GUI from any thread."""
        if not self.gui_instance:
            return
        
        try:
            if hasattr(self.gui_instance, 'root') and self.gui_instance.root:
                # Use tkinter's thread-safe after() method
                self.gui_instance.root.after(0, update_func)
        except Exception as e:
            logger.debug(f"[DEBUG] GUI update skipped: {e}")
    
    def _on_avatar_connected(self):
        """Handle avatar connection."""
        self.connection_status['vtube_connected'] = True
        self.connection_status['expressions_active'] = True
        
        logger.info("[AVATAR-GUI] Avatar connected")
        
        # Idle animations disabled - using VTuber Studio built-in idle system instead
        logger.info("[AVATAR-GUI] Idle animations disabled - relying on VTuber Studio built-in idle")
        
        # Update GUI if available (safe threading)
        self._safe_gui_update(lambda: self.gui_instance.update_avatar_status() if hasattr(self.gui_instance, 'update_avatar_status') else None)
        
        # Add chat message to indicate connection
        self._safe_gui_update(lambda: self.gui_instance.add_to_chat(
            "System", "[AVATAR] Connected to VTuber Studio successfully!"
        ) if hasattr(self.gui_instance, 'add_to_chat') else None)
    
    def _on_avatar_disconnected(self):
        """Handle avatar disconnection."""
        self.connection_status['vtube_connected'] = False
        self.connection_status['expressions_active'] = False
        self.connection_status['lip_sync_active'] = False
        
        logger.info("[AVATAR-GUI] Avatar disconnected")
        
        # Update GUI if available (safe threading)
        self._safe_gui_update(lambda: self.gui_instance.update_avatar_status() if hasattr(self.gui_instance, 'update_avatar_status') else None)
    
    def _on_expression_started(self, expressions):
        """Handle expression start."""
        self.current_state['current_expressions'] = expressions
        self.statistics['total_expressions'] += len(expressions)
        self.statistics['last_expression_time'] = time.time()
        self.current_state['last_activity'] = 'expression'
        
        logger.debug(f"[AVATAR-GUI] Expressions started: {expressions}")
    
    def _on_expression_finished(self, expression_name):
        """Handle expression completion."""
        if expression_name in self.current_state['current_expressions']:
            self.current_state['current_expressions'].remove(expression_name)
        
        logger.debug(f"[AVATAR-GUI] Expression finished: {expression_name}")
    
    def _on_speaking_started(self, audio_file):
        """Handle speaking start."""
        self.current_state['is_speaking'] = True
        self.connection_status['lip_sync_active'] = True
        self.statistics['lip_sync_sessions'] += 1
        self.current_state['last_activity'] = 'speaking'
        
        logger.debug("[AVATAR-GUI] Speaking started")
    
    def _on_speaking_stopped(self):
        """Handle speaking stop."""
        self.current_state['is_speaking'] = False
        self.connection_status['lip_sync_active'] = False
        
        logger.debug("[AVATAR-GUI] Speaking stopped")
    
    def _on_avatar_error(self, error_message):
        """Handle avatar errors."""
        logger.error(f"[AVATAR-GUI] Avatar error: {error_message}")
        
        # Add to GUI chat if available
        self._safe_gui_update(lambda: self.gui_instance.add_to_chat(
            "System", f"[AVATAR] Error: {error_message}"
        ) if hasattr(self.gui_instance, 'add_to_chat') else None)
    
    def process_joc_response(self, text: str) -> bool:
        """
        Process Jo-C's response for avatar expressions.
        
        Args:
            text: Jo-C's response text
            
        Returns:
            bool: True if processed successfully
        """
        if not self.auto_expressions or not self.avatar_controller:
            return False
        
        try:
            success = self.avatar_controller.process_joc_response(text)
            if success:
                logger.debug("[AVATAR-GUI] Processed Jo-C response for expressions")
            return success
        except Exception as e:
            logger.error(f"[ERROR] Failed to process Jo-C response: {e}")
            return False
    
    def start_speaking(self, audio_file: Optional[str] = None) -> bool:
        """
        Start speaking mode for lip sync.
        
        Args:
            audio_file: Optional audio file for analysis
            
        Returns:
            bool: True if started successfully
        """
        if not self.auto_lip_sync or not self.avatar_controller:
            return False
        
        try:
            self.avatar_controller.start_speaking(audio_file)
            return True
        except Exception as e:
            logger.error(f"[ERROR] Failed to start speaking: {e}")
            return False
    
    def stop_speaking(self) -> bool:
        """
        Stop speaking mode.
        
        Returns:
            bool: True if stopped successfully
        """
        if not self.avatar_controller:
            return False
        
        try:
            self.avatar_controller.stop_speaking()
            return True
        except Exception as e:
            logger.error(f"[ERROR] Failed to stop speaking: {e}")
            return False
    
    def trigger_manual_expression(self, expression_name: str, intensity: Optional[ExpressionIntensity] = None) -> bool:
        """
        Manually trigger an expression.
        
        Args:
            expression_name: Name of expression to trigger
            intensity: Optional intensity level
            
        Returns:
            bool: True if triggered successfully
        """
        if not self.avatar_controller:
            return False
        
        try:
            return self.avatar_controller.trigger_manual_expression(expression_name, intensity)
        except Exception as e:
            logger.error(f"[ERROR] Failed to trigger expression: {e}")
            return False
    
    def reconnect_vtube_studio(self) -> bool:
        """
        Reconnect to VTuber Studio.
        
        Returns:
            bool: True if reconnection started successfully
        """
        if not self.avatar_controller:
            return False
        
        try:
            # Stop the simple client and restart it
            if hasattr(self.avatar_controller, 'vtube_client') and self.avatar_controller.vtube_client:
                self.avatar_controller.vtube_client.stop()
            
            # Wait a moment
            time.sleep(1.0)
            
            # Restart simple connection
            if hasattr(self.avatar_controller, '_start_simple_connection'):
                self.avatar_controller._start_simple_connection()
            
            return True
        except Exception as e:
            logger.error(f"[ERROR] Failed to reconnect: {e}")
            return False
    
    def get_available_expressions(self) -> list:
        """Get list of available expressions."""
        if not self.avatar_controller:
            return []
        
        try:
            return self.avatar_controller.get_available_expressions()
        except Exception as e:
            logger.error(f"[ERROR] Failed to get expressions: {e}")
            return []
    
    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive status information."""
        # Get VTuber Studio status from the controller if available
        vtube_status = {}
        if self.avatar_controller and self.avatar_controller.vtube_client:
            vtube_status = self.avatar_controller.vtube_client.get_connection_status()
        
        return {
            'connection_status': self.connection_status,
            'statistics': self.statistics,
            'current_state': self.current_state,
            'settings': {
                'auto_expressions': self.auto_expressions,
                'auto_lip_sync': self.auto_lip_sync,
                'idle_animations': self.idle_animations
            },
            'is_initialized': self.is_initialized,
            'vtube_studio': vtube_status  # Add the expected vtube_studio field
        }
    
    def shutdown(self):
        """Shutdown the avatar system."""
        try:
            if self.avatar_controller:
                # Stop the simple client
                if hasattr(self.avatar_controller, 'vtube_client') and self.avatar_controller.vtube_client:
                    self.avatar_controller.vtube_client.stop()
                self.avatar_controller = None
            
            self.is_initialized = False
            logger.info("[AVATAR-GUI] Avatar system shutdown complete")
            
        except Exception as e:
            logger.error(f"[ERROR] Avatar shutdown error: {e}")

# Integration helper functions
def integrate_avatar_with_joc_gui(gui_instance, enable_avatar=True, host="localhost", port=8001) -> Optional[JoCAvatarGUIIntegration]:
    """
    Integrate avatar system with Jo-C's GUI.
    
    Args:
        gui_instance: Jo-C's main GUI instance
        enable_avatar: Whether to auto-initialize avatar features (for user-controlled mode, set False)
        host: VTuber Studio host
        port: VTuber Studio port
        
    Returns:
        JoCAvatarGUIIntegration instance or None if failed
    """
    try:
        # Always create integration instance (user-controlled or auto-enabled)
        avatar_integration = JoCAvatarGUIIntegration(gui_instance, host, port)
        
        if enable_avatar:
            # Auto-initialize the system (old behavior)
            logger.info("[AVATAR-GUI] Auto-initializing avatar system...")
            success = avatar_integration.initialize()
            
            if success:
                # Attach to GUI instance with persistence protection
                gui_instance.avatar_controller = avatar_integration
                gui_instance._protected_avatar_controller = avatar_integration
                logger.info(f"[SUCCESS] Avatar auto-integrated with Jo-C GUI. Reference: {avatar_integration}")
                return avatar_integration
            else:
                logger.error("[ERROR] Avatar auto-initialization failed")
                return None
        else:
            # User-controlled mode - create instance but don't auto-connect
            logger.info("[AVATAR-GUI] Avatar integration created for user-controlled mode")
            gui_instance.avatar_controller = avatar_integration
            gui_instance._protected_avatar_controller = avatar_integration
            logger.info(f"[SUCCESS] Avatar integration ready for user control. Reference: {avatar_integration}")
            logger.info(f"[DEBUG] About to return avatar_integration: {avatar_integration}")
            logger.info(f"[DEBUG] gui_instance.avatar_controller set to: {gui_instance.avatar_controller}")
            return avatar_integration
            
    except Exception as e:
        logger.error(f"[ERROR] Avatar integration error: {e}")
        return None

def create_avatar_enhanced_tts_wrapper(original_tts_method, avatar_integration):
    """
    Create a TTS wrapper that includes avatar lip sync.
    
    Args:
        original_tts_method: Original TTS speak method
        avatar_integration: Avatar integration instance
        
    Returns:
        Enhanced TTS method with avatar integration
    """
    def enhanced_tts_method(text, *args, **kwargs):
        try:
            # Start avatar speaking
            if avatar_integration and avatar_integration.auto_lip_sync:
                avatar_integration.start_speaking()
            
            # Call original TTS method
            result = original_tts_method(text, *args, **kwargs)
            
            # Schedule stop speaking after TTS duration
            if avatar_integration and avatar_integration.auto_lip_sync:
                def stop_speaking_delayed():
                    time.sleep(3.0)  # Approximate TTS duration
                    avatar_integration.stop_speaking()
                
                threading.Thread(target=stop_speaking_delayed, daemon=True).start()
            
            return result
            
        except Exception as e:
            logger.error(f"[ERROR] Enhanced TTS error: {e}")
            return original_tts_method(text, *args, **kwargs)
    
    return enhanced_tts_method

# Testing function
def test_avatar_integration():
    """Test the avatar integration system."""
    logger.info("[TEST] Testing avatar integration...")
    
    # Create mock GUI instance
    class MockGUI:
        def __init__(self):
            self.avatar_controller = None
        
        def add_to_chat(self, sender, message):
            print(f"[CHAT] {sender}: {message}")
        
        def update_avatar_status(self):
            print("[GUI] Avatar status updated")
    
    mock_gui = MockGUI()
    
    # Test integration
    avatar_integration = integrate_avatar_with_joc_gui(mock_gui, enable_avatar=True)
    
    if avatar_integration:
        # Test expression processing
        test_text = "*adjusts glasses* This is a test of the avatar integration system!"
        avatar_integration.process_joc_response(test_text)
        
        # Test manual expression
        avatar_integration.trigger_manual_expression("surprised")
        
        # Test status
        status = avatar_integration.get_status()
        print(f"[TEST] Avatar status: {status}")
        
        # Cleanup
        avatar_integration.shutdown()
        
        logger.info("[SUCCESS] Avatar integration test completed")
        return True
    else:
        logger.error("[ERROR] Avatar integration test failed")
        return False

if __name__ == "__main__":
    test_avatar_integration()
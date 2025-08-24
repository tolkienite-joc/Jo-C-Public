"""
Voice Input Handler - Unified voice and text processing for Jo-C
================================================================
Handles voice input exactly the same as text input with no context loss.
Provides seamless flow between text and voice conversations.
"""

import logging
import threading
from typing import Optional, Callable, Any

logger = logging.getLogger(__name__)

class VoiceInputHandler:
    """
    Unified voice input handler for Jo-C
    Treats voice input exactly the same as text input for seamless conversation flow
    """
    
    def __init__(self, message_processor: Optional[Callable] = None):
        """
        Initialize voice input handler
        
        Args:
            message_processor: Function to process messages (same as text input)
        """
        self.message_processor = message_processor
        self.stt_manager = None
        self.tts_manager = None
        
        # Voice session state
        self.voice_mode_active = False
        self.last_input_was_voice = False
        
        logger.info("[VOICE] Voice input handler initialized")
    
    def set_stt_manager(self, stt_manager):
        """Set STT manager instance"""
        self.stt_manager = stt_manager
        if stt_manager:
            # Set this handler as the STT callback
            stt_manager.callback = self._process_voice_input
            stt_manager.set_tts_manager(self.tts_manager)
    
    def set_tts_manager(self, tts_manager):
        """Set TTS manager instance"""
        self.tts_manager = tts_manager
        if self.stt_manager:
            self.stt_manager.set_tts_manager(tts_manager)
    
    def set_message_processor(self, processor: Callable):
        """Set the message processor function (same as used for text)"""
        self.message_processor = processor
    
    def _process_voice_input(self, transcript: str, source: str = "voice"):
        """
        Process voice input exactly the same as text input
        This ensures unified memory and no context loss
        
        Args:
            transcript: Transcribed text from speech
            source: Input source identifier
        """
        if not transcript or not transcript.strip():
            return
        
        transcript = transcript.strip()
        logger.info(f"[VOICE] Processing voice input: {transcript}")
        
        # Mark that last input was voice for response handling
        self.last_input_was_voice = True
        
        # Process exactly the same as text input
        if self.message_processor:
            # Call the same message processor used for text
            # This ensures unified memory integration and identical Jo-C responses
            self.message_processor(transcript, input_source="voice")
        else:
            logger.warning("[VOICE] No message processor set - voice input ignored")
    
    def start_push_to_talk(self) -> bool:
        """Start push-to-talk recording"""
        if not self.stt_manager or not self.stt_manager.is_ready():
            logger.error("[VOICE] STT manager not available")
            return False
        
        logger.info("[VOICE] Starting push-to-talk...")
        return self.stt_manager.start_push_to_talk()
    
    def stop_push_to_talk(self) -> bool:
        """Stop push-to-talk recording and process"""
        if not self.stt_manager:
            return False
        
        logger.info("[VOICE] Stopping push-to-talk...")
        return self.stt_manager.stop_push_to_talk()
    
    def interrupt_tts_if_speaking(self):
        """Interrupt TTS if currently speaking (for responsive voice conversations)"""
        if self.tts_manager and self.tts_manager.is_currently_speaking():
            logger.info("[VOICE] Interrupting TTS for voice input")
            self.tts_manager.stop_current_speech()
            return True
        return False
    
    def handle_response_for_voice(self, response: str, should_speak: bool = True):
        """
        Handle Jo-C's response when last input was voice
        
        Args:
            response: Jo-C's response text
            should_speak: Whether to speak the response
        """
        if self.last_input_was_voice and should_speak and self.tts_manager:
            logger.info("[VOICE] Speaking response to voice input")
            self.tts_manager.speak_in_thread(response)
        
        # Reset voice input flag
        self.last_input_was_voice = False
    
    def toggle_voice_mode(self) -> bool:
        """Toggle voice mode on/off"""
        self.voice_mode_active = not self.voice_mode_active
        logger.info(f"[VOICE] Voice mode: {'ON' if self.voice_mode_active else 'OFF'}")
        return self.voice_mode_active
    
    def is_voice_mode_active(self) -> bool:
        """Check if voice mode is active"""
        return self.voice_mode_active
    
    def is_ready(self) -> bool:
        """Check if voice input system is ready"""
        return (self.stt_manager and self.stt_manager.is_ready() and 
                self.message_processor is not None)
    
    def get_status(self) -> dict:
        """Get voice input system status"""
        return {
            "ready": self.is_ready(),
            "voice_mode_active": self.voice_mode_active,
            "stt_available": self.stt_manager.is_ready() if self.stt_manager else False,
            "tts_available": self.tts_manager.is_ready() if self.tts_manager else False,
            "last_input_was_voice": self.last_input_was_voice
        }

class UnifiedMessageProcessor:
    """
    Wrapper for GUI message processing to handle both text and voice uniformly
    """
    
    def __init__(self, gui_instance):
        """
        Initialize with GUI instance
        
        Args:
            gui_instance: Jo-C GUI instance with _process_message method
        """
        self.gui = gui_instance
        self.voice_handler = None
    
    def set_voice_handler(self, voice_handler: VoiceInputHandler):
        """Set voice handler for response management"""
        self.voice_handler = voice_handler
    
    def process_message(self, message: str, input_source: str = "text"):
        """
        Process message uniformly for both text and voice
        
        Args:
            message: User message
            input_source: "text" or "voice"
        """
        if not self.gui:
            return
        
        # Add to chat display with appropriate label
        source_label = "You (Voice)" if input_source == "voice" else "You"
        
        # Use GUI's thread-safe method to add to chat
        if hasattr(self.gui, 'root') and self.gui.root:
            self.gui.root.after(0, lambda: self.gui.add_to_chat(source_label, message))
        
        # Process message using existing GUI logic in background thread
        # This ensures identical processing for voice and text
        def process_in_thread():
            # Call GUI's existing message processing
            if hasattr(self.gui, '_process_message'):
                # Temporarily store input source for response handling
                original_process = self.gui._process_message
                
                def enhanced_process(msg):
                    # Process normally
                    result = original_process(msg)
                    
                    # If this was voice input and we have a voice handler,
                    # the response should be spoken
                    if (input_source == "voice" and self.voice_handler and 
                        hasattr(self.gui, 'last_joc_response')):
                        self.voice_handler.handle_response_for_voice(
                            self.gui.last_joc_response, should_speak=True
                        )
                    
                    return result
                
                enhanced_process(message)
            
        # Start processing in background thread
        threading.Thread(target=process_in_thread, daemon=True).start()
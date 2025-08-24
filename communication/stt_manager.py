"""
Jo-C STT Manager - Local Faster Whisper Implementation
Provides low-latency speech-to-text with push-to-talk and TTS interruption
"""

import asyncio
import threading
import time
import logging
import numpy as np
from typing import Optional, Callable, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

try:
    import pyaudio
    import wave
    import tempfile
    import os
    from openai import OpenAI
    STT_AVAILABLE = True
except ImportError as e:
    logger.warning(f"STT dependencies not available: {e}")
    STT_AVAILABLE = False

# Global hotkey support
GLOBAL_HOTKEY_AVAILABLE = False
try:
    from pynput import keyboard
    GLOBAL_HOTKEY_AVAILABLE = True
    logger.info("[STT] Global hotkey support available")
except ImportError:
    logger.warning("[STT] Global hotkey support not available (install pynput: pip install pynput)")
    GLOBAL_HOTKEY_AVAILABLE = False

@dataclass
class STTConfig:
    """STT system configuration"""
    api_provider: str = "openai"  # openai, local
    model_name: str = "whisper-1"  # OpenAI Whisper model
    
    # Audio settings
    sample_rate: int = 16000
    channels: int = 1
    chunk_size: int = 1024
    
    # Voice activity detection
    vad_threshold: float = 0.02
    silence_timeout: float = 1.5  # seconds of silence before processing
    
    # Push-to-talk settings
    ptt_enabled: bool = True
    continuous_mode: bool = False
    global_hotkey_enabled: bool = True  # Enable global Alt key detection

class STTManager:
    """
    Jo-C STT Manager with local Faster Whisper processing
    Features:
    - Local processing with Faster Whisper
    - Push-to-talk support
    - TTS interruption capability
    - Unified memory integration
    - Voice Activity Detection
    """
    
    def __init__(self, config: Optional[STTConfig] = None, callback: Optional[Callable] = None):
        self.config = config or STTConfig()
        self.callback = callback
        
        # System state
        self.is_available = STT_AVAILABLE
        self.is_initialized = False
        self.is_listening = False
        self.is_recording = False
        
        # Audio components
        self.audio = None
        self.stream = None
        self.openai_client = None
        
        # Threading
        self.audio_thread = None
        self.processing_thread = None
        self.stop_event = threading.Event()
        
        # Audio data
        self.audio_buffer = []
        self.recording_buffer = []
        
        # TTS interruption
        self.tts_manager = None
        
        # Global hotkey state
        self.hotkey_listener = None
        self.alt_pressed = False
        self.hotkey_lock = threading.Lock()
        self.last_hotkey_time = 0
        self.hotkey_debounce_time = 0.3  # 300ms debounce
        
        if self.is_available:
            self._initialize_system()
    
    def _initialize_system(self):
        """Initialize STT system components"""
        try:
            # Initialize PyAudio
            self.audio = pyaudio.PyAudio()
            
            # Initialize OpenAI client
            # Force load from .env file to override system environment
            api_key = None
            try:
                from dotenv import load_dotenv
                import configparser
                env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
                
                # Read directly from .env file
                with open(env_path, 'r') as f:
                    for line in f:
                        if line.startswith('OPENAI_API_KEY='):
                            api_key = line.split('=', 1)[1].strip()
                            break
                
                # Fallback to dotenv loading
                if not api_key:
                    load_dotenv(env_path, override=True)
                    api_key = os.getenv('OPENAI_API_KEY')
            except:
                api_key = os.getenv('OPENAI_API_KEY')
            logger.info(f"[STT] Environment OPENAI_API_KEY: {api_key[-10:] if api_key else 'None'}")
            if not api_key:
                # Try reading from file
                try:
                    with open('openai_key.txt', 'r') as f:
                        api_key = f.read().strip()
                except:
                    pass
            
            if not api_key:
                logger.error("[STT] No OpenAI API key found")
                self.is_available = False
                return
            
            # DEBUG: Log the key being used (last 6 chars for security)
            logger.info(f"[STT] Using OpenAI API key ending in: ...{api_key[-6:]}")
            
            self.openai_client = OpenAI(api_key=api_key)
            logger.info("[STT] OpenAI Whisper API client initialized")
            
            self.is_initialized = True
            logger.info("[STT] OpenAI Whisper STT system initialized successfully")
            
        except Exception as e:
            logger.error(f"[STT] Failed to initialize: {e}")
            self.is_available = False
    
    def set_tts_manager(self, tts_manager):
        """Set TTS manager for interruption capability"""
        self.tts_manager = tts_manager
    
    def is_ready(self) -> bool:
        """Check if STT system is ready for use"""
        return self.is_available and self.is_initialized
    
    def start_push_to_talk(self) -> bool:
        """Start push-to-talk recording"""
        if not self.is_ready() or self.is_recording:
            return False
        
        try:
            # Interrupt TTS if speaking
            if self.tts_manager and hasattr(self.tts_manager, 'stop_current_speech'):
                self.tts_manager.stop_current_speech()
            
            # Start audio stream
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.config.channels,
                rate=self.config.sample_rate,
                input=True,
                frames_per_buffer=self.config.chunk_size
            )
            
            self.is_recording = True
            self.recording_buffer = []
            self.stop_event.clear()
            
            # Start recording thread
            self.audio_thread = threading.Thread(target=self._record_audio, daemon=True)
            self.audio_thread.start()
            
            logger.info("[STT] Push-to-talk recording started")
            return True
            
        except Exception as e:
            logger.error(f"[STT] Failed to start recording: {e}")
            return False
    
    def stop_push_to_talk(self) -> bool:
        """Stop push-to-talk recording and process audio"""
        if not self.is_recording:
            return False
        
        try:
            self.is_recording = False
            self.stop_event.set()
            
            # Wait for recording thread to finish
            if self.audio_thread and self.audio_thread.is_alive():
                self.audio_thread.join(timeout=2.0)
            
            # Close audio stream
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
            
            # Process recorded audio
            if self.recording_buffer:
                self._process_recorded_audio()
            
            logger.info("[STT] Push-to-talk recording stopped")
            return True
            
        except Exception as e:
            logger.error(f"[STT] Failed to stop recording: {e}")
            return False
    
    def _record_audio(self):
        """Record audio in background thread"""
        while self.is_recording and not self.stop_event.is_set():
            try:
                data = self.stream.read(self.config.chunk_size, exception_on_overflow=False)
                self.recording_buffer.append(data)
            except Exception as e:
                logger.error(f"[STT] Audio recording error: {e}")
                break
    
    def _process_recorded_audio(self):
        """Process recorded audio with OpenAI Whisper API"""
        if not self.recording_buffer:
            return
        
        try:
            # Convert audio data to numpy array
            audio_data = b''.join(self.recording_buffer)
            audio_np = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Check if audio has sufficient volume
            if np.max(np.abs(audio_np)) < self.config.vad_threshold:
                logger.info("[STT] Audio too quiet, skipping transcription")
                return
            
            # Save audio to temporary WAV file for OpenAI API
            temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            try:
                # Convert to int16 and save as WAV
                audio_int16 = (np.clip(audio_np, -1, 1) * 32767).astype(np.int16)
                
                with wave.open(temp_wav.name, 'wb') as wf:
                    wf.setnchannels(self.config.channels)
                    wf.setsampwidth(2)  # 16-bit
                    wf.setframerate(self.config.sample_rate)
                    wf.writeframes(audio_int16.tobytes())
                
                # Transcribe with OpenAI Whisper API
                logger.info("[STT] Processing audio with OpenAI Whisper API...")
                with open(temp_wav.name, "rb") as audio_file:
                    response = self.openai_client.audio.transcriptions.create(
                        model=self.config.model_name,
                        file=audio_file,
                        language="en"
                    )
                
                transcript = response.text.strip()
                
                if transcript and len(transcript) > 2:
                    logger.info(f"[STT] Transcribed: {transcript}")
                    
                    # Send to callback (unified with text input)
                    if self.callback:
                        self.callback(transcript, source="voice")
                else:
                    logger.info("[STT] No speech detected in audio")
                    
            finally:
                # Clean up temporary file
                try:
                    os.unlink(temp_wav.name)
                except:
                    pass
                
        except Exception as e:
            logger.error(f"[STT] Transcription failed: {e}")
    
    def start_continuous_listening(self) -> bool:
        """Start continuous listening mode (future enhancement)"""
        # Implementation for continuous mode with VAD
        # Currently focusing on push-to-talk
        logger.info("[STT] Continuous mode not yet implemented, use push-to-talk")
        return False
    
    def stop_continuous_listening(self) -> bool:
        """Stop continuous listening mode"""
        self.is_listening = False
        return True
    
    def _start_global_hotkeys(self):
        """Start global Alt key detection"""
        try:
            def on_press(key):
                try:
                    if (key == keyboard.Key.alt_l or key == keyboard.Key.alt_r):
                        with self.hotkey_lock:
                            if not self.is_recording:
                                # Start recording on press
                                logger.info("[STT] Alt pressed - starting recording")
                                self.start_push_to_talk()
                except Exception as e:
                    logger.debug(f"[STT] Hotkey press error: {e}")
            
            def on_release(key):
                try:
                    if (key == keyboard.Key.alt_l or key == keyboard.Key.alt_r):
                        with self.hotkey_lock:
                            if self.is_recording:
                                # Stop recording on release
                                logger.info("[STT] Alt released - stopping recording")
                                self.stop_push_to_talk()
                except Exception as e:
                    logger.debug(f"[STT] Hotkey release error: {e}")
            
            self.hotkey_listener = keyboard.Listener(
                on_press=on_press,
                on_release=on_release,
                suppress=False
            )
            self.hotkey_listener.start()
            logger.info("[STT] Global Alt hotkey detection started")
            
        except Exception as e:
            logger.error(f"[STT] Failed to start global hotkeys: {e}")
    
    def _stop_global_hotkeys(self):
        """Stop global hotkey detection"""
        try:
            if self.hotkey_listener:
                self.hotkey_listener.stop()
                self.hotkey_listener = None
                logger.info("[STT] Global hotkey detection stopped")
        except Exception as e:
            logger.error(f"[STT] Error stopping global hotkeys: {e}")
    
    def cleanup(self):
        """Clean up STT resources"""
        try:
            # Stop global hotkeys
            self._stop_global_hotkeys()
            
            if self.is_recording:
                self.stop_push_to_talk()
            
            if self.stream:
                self.stream.close()
            
            if self.audio:
                self.audio.terminate()
                
            logger.info("[STT] STT system cleaned up")
            
        except Exception as e:
            logger.error(f"[STT] Cleanup error: {e}")
    
    def get_status(self) -> dict:
        """Get STT system status"""
        return {
            "available": self.is_available,
            "initialized": self.is_initialized,
            "listening": self.is_listening,
            "recording": self.is_recording,
            "global_hotkeys": self.hotkey_listener is not None,
            "alt_pressed": self.alt_pressed,
            "model": self.config.model_size if self.is_available else None,
            "device": self.config.device if self.is_available else None
        }
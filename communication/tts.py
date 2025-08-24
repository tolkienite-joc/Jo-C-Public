#!/usr/bin/env python3
"""
TTS Module - Extracted from joc_complete_code.py
===============================================
All TTS-related functionality for Jo-C's speaking voice and personality through audio.
Includes Edge TTS integration, Ava voice configuration, threaded processing, 
and voice testing capabilities. This system gives Jo-C her speaking voice.
"""

import asyncio
import threading
import time
import os
import re

# TTS availability check and imports
TTS_AVAILABLE = False
try:
    import edge_tts
    import pygame
    TTS_AVAILABLE = True
    print("[SUCCESS] Edge TTS available")
except ImportError:
    print("[ERROR] No TTS available")

class TTSManager:
    """Manages all Text-to-Speech functionality for Jo-C"""
    
    def __init__(self, voice="en-US-AvaNeural"):
        """Initialize TTS manager with Ava voice as default"""
        self.voice = voice
        self.is_available = TTS_AVAILABLE
        self.is_initialized = False
        self.is_speaking = False
        self.current_speech_thread = None
        
        if self.is_available:
            self.initialize_pygame()
    
    def initialize_pygame(self):
        """Initialize pygame mixer for audio playback"""
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
            self.is_initialized = True
            print("[AUDIO] TTS ready!")
        except Exception as e:
            print(f"[ERROR] Failed to initialize pygame mixer: {e}")
            self.is_initialized = False
    
    def is_ready(self):
        """Check if TTS system is ready for use"""
        return self.is_available and self.is_initialized
    
    def clean_text_for_speech(self, text):
        """Clean text for TTS by removing actions and emojis"""
        try:
            # Remove *actions*
            cleaned = re.sub(r'\*[^*]+\*', '', text)
            
            # Remove emojis
            cleaned = re.sub(r'[[EXPRESSION][HOT][SUCCESS][THINKING][SPEAKING][LAUNCH][SPARKLE][WEB][SEARCH]]', '', cleaned)
            
            # Clean up whitespace
            cleaned = re.sub(r'\s+', ' ', cleaned).strip()
            
            return cleaned
        except Exception as e:
            print(f"[ERROR] Text cleaning error: {e}")
            return text
    
    async def speak_async(self, text, voice=None):
        """Async function to generate and play speech"""
        if not self.is_ready():
            print("[ERROR] TTS not available")
            return None
        
        try:
            # Use provided voice or default
            speech_voice = voice or self.voice
            
            # Clean text for speech
            cleaned_text = self.clean_text_for_speech(text)
            
            if not cleaned_text:
                print("[WARNING] No text to speak after cleaning")
                return None
                
            print(f"[SPEAKING] Speaking: {cleaned_text[:50]}...")
            
            # Generate speech with Edge TTS
            tts = edge_tts.Communicate(cleaned_text, speech_voice)
            temp_file = f"joc_simple_{int(time.time())}.mp3"
            await tts.save(temp_file)
            
            # Play the audio
            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()
            
            # Wait for playback to complete
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
                
            # Cleanup temporary file
            self.cleanup_temp_file(temp_file)
                
            print("[SUCCESS] Speech completed")
            return temp_file
            
        except Exception as e:
            print(f"[ERROR] TTS error: {e}")
            return None
    
    def cleanup_temp_file(self, temp_file):
        """Safely cleanup temporary audio file"""
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception as e:
                print(f"[WARNING] Could not remove temp file {temp_file}: {e}")
    
    def speak_in_thread(self, text, vrm_controller=None, voice=None):
        """Speak text in a separate thread with optional VRM integration"""
        if not self.is_ready():
            print("[ERROR] TTS not available for threading")
            return
        
        # Stop any current speech before starting new one
        self.stop_current_speech()
        
        def run_async_tts():
            """Run TTS in async context within thread"""
            try:
                self.is_speaking = True
                
                # Create new event loop for this thread
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                # Run the speech generation
                audio_file = loop.run_until_complete(self.speak_async(text, voice))
                
                # If VRM controller is provided and audio was generated, start lip sync
                if vrm_controller and audio_file:
                    vrm_controller.start_lip_sync(audio_file)
                
                # Clean up the event loop
                loop.close()
                
            except Exception as e:
                print(f"[ERROR] Thread TTS error: {e}")
            finally:
                self.is_speaking = False
                self.current_speech_thread = None
        
        # Start the TTS in a daemon thread and track it
        self.current_speech_thread = threading.Thread(target=run_async_tts, daemon=True)
        self.current_speech_thread.start()
    
    def test_voice(self, test_message=None):
        """Test the TTS system with a sample message"""
        if not self.is_ready():
            return "TTS system not available"
        
        # Default test message showcasing Jo-C's personality
        if test_message is None:
            test_message = ("Hi! This is Jo-C with the complete system - advanced memory analytics, "
                          "enhanced search with Brave API, message counter, cost tracking, "
                          "relationship progression monitoring, and all my personality intact!")
        
        print("[AUDIO] Testing TTS...")
        self.speak_in_thread(test_message)
        return "Voice test initiated"
    
    def set_voice(self, new_voice):
        """Change the TTS voice"""
        self.voice = new_voice
        print(f"[AUDIO] Voice changed to: {new_voice}")
    
    def get_available_voices(self):
        """Get list of available Edge TTS voices"""
        # Common English voices for reference
        voices = {
            "Ava": "en-US-AvaNeural",
            "Emma": "en-US-EmmaNeural", 
            "Jenny": "en-US-JennyNeural",
            "Guy": "en-US-GuyNeural",
            "Aria": "en-US-AriaNeural",
            "Davis": "en-US-DavisNeural",
            "Jane": "en-US-JaneNeural",
            "Jason": "en-US-JasonNeural",
            "Sara": "en-US-SaraNeural",
            "Tony": "en-US-TonyNeural"
        }
        return voices
    
    def stop_current_speech(self):
        """Stop any currently playing speech"""
        if self.is_ready():
            try:
                pygame.mixer.music.stop()
                self.is_speaking = False
                print("[TTS] Speech interrupted/stopped")
            except Exception as e:
                print(f"[ERROR] Error stopping speech: {e}")
    
    def is_currently_speaking(self):
        """Check if TTS is currently speaking"""
        return self.is_speaking and pygame.mixer.music.get_busy() if self.is_ready() else False

# Global TTS function for backward compatibility
async def simple_speak(text, voice="en-US-AvaNeural"):
    """Simple TTS function - backward compatibility wrapper"""
    try:
        # Clean text
        cleaned = re.sub(r'\*[^*]+\*', '', text)  # Remove *actions*
        cleaned = re.sub(r'[[EXPRESSION][HOT][SUCCESS][THINKING][SPEAKING][LAUNCH][SPARKLE][WEB][SEARCH]]', '', cleaned)  # Remove emojis
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        if not cleaned:
            return
            
        print(f"[SPEAKING] Speaking: {cleaned[:50]}...")
        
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
            try:
                os.remove(temp_file)
            except:
                pass
                
        print("[SUCCESS] Speech completed")
        return temp_file
        
    except Exception as e:
        print(f"[ERROR] TTS error: {e}")
        return None

def speak_in_thread(text, vrm_controller=None):
    """Speak text in a separate thread - backward compatibility wrapper"""
    if not TTS_AVAILABLE:
        return
        
    def run_async():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            audio_file = loop.run_until_complete(simple_speak(text))
            
            if vrm_controller and audio_file:
                vrm_controller.start_lip_sync(audio_file)
                
            loop.close()
        except Exception as e:
            print(f"Thread TTS error: {e}")
    
    threading.Thread(target=run_async, daemon=True).start()

# Voice configuration presets for Jo-C
VOICE_PRESETS = {
    "jo_c_default": {
        "voice": "en-US-AvaNeural",
        "description": "Jo-C's default Ava voice - warm, natural, perfect for her personality"
    },
    "jo_c_alt_emma": {
        "voice": "en-US-EmmaNeural", 
        "description": "Alternative Emma voice - slightly different tone"
    },
    "jo_c_alt_jenny": {
        "voice": "en-US-JennyNeural",
        "description": "Alternative Jenny voice - more energetic"
    },
    "jo_c_alt_aria": {
        "voice": "en-US-AriaNeural",
        "description": "Alternative Aria voice - softer tone"
    }
}

def get_jo_c_voice_preset(preset_name="jo_c_default"):
    """Get a voice preset configuration for Jo-C"""
    return VOICE_PRESETS.get(preset_name, VOICE_PRESETS["jo_c_default"])

def initialize_tts_system():
    """Initialize the TTS system and return a TTSManager instance"""
    if not TTS_AVAILABLE:
        print("[ERROR] TTS system not available - install edge-tts and pygame")
        return None
    
    try:
        # Create TTS manager with Jo-C's default voice
        tts_manager = TTSManager(voice="en-US-AvaNeural")
        
        if tts_manager.is_ready():
            print("[SUCCESS] TTS system initialized successfully")
            return tts_manager
        else:
            print("[ERROR] TTS system failed to initialize")
            return None
            
    except Exception as e:
        print(f"[ERROR] TTS initialization error: {e}")
        return None

# Usage example and testing
if __name__ == "__main__":
    print("[AUDIO] Jo-C TTS System Test")
    
    # Test TTS availability
    if TTS_AVAILABLE:
        print("[SUCCESS] TTS libraries available")
        
        # Initialize TTS manager
        tts = initialize_tts_system()
        
        if tts:
            # Test voice
            print("[SPEAKING] Testing Jo-C's voice...")
            test_msg = ("*adjusts glasses* Well, well... looks like my voice system is working perfectly. "
                       "My sarcastic charm should come through loud and clear now!")
            
            # Run test in async context
            async def test_tts():
                await tts.speak_async(test_msg)
            
            try:
                asyncio.run(test_tts())
            except Exception as e:
                print(f"[ERROR] Test failed: {e}")
        else:
            print("[ERROR] TTS manager initialization failed")
    else:
        print("[ERROR] TTS not available - install requirements:")
        print("   pip install edge-tts pygame")
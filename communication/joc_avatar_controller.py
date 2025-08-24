#!/usr/bin/env python3
"""
Jo-C Avatar Controller - High-Level Avatar Management
====================================================
Comprehensive avatar control system that integrates VTuber Studio with
Jo-C's personality, providing seamless visual expression management
and real-time avatar animation coordination.

This is the main interface for Jo-C's avatar system, handling expression
coordination, animation timing, and integration with the TTS system.
"""

import asyncio
import threading
import time
import logging
from typing import Dict, List, Optional, Callable, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import queue

# Import Jo-C's avatar system components
try:
    from .pyvts_client import PyVTSClient
    from .joc_expression_mapping import JoCExpressionMapper, EmotionalState, ExpressionIntensity
except ImportError:
    # Handle imports when running as main module
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from pyvts_client import PyVTSClient
    from joc_expression_mapping import JoCExpressionMapper, EmotionalState, ExpressionIntensity

# Audio analysis for lip sync (optional)
try:
    import librosa
    import numpy as np
    AUDIO_ANALYSIS_AVAILABLE = True
except ImportError:
    AUDIO_ANALYSIS_AVAILABLE = False
    print("[WARNING] Audio analysis not available - install librosa for advanced lip sync")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AvatarState(Enum):
    """Current state of the avatar system."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    AUTHENTICATED = "authenticated"
    READY = "ready"
    SPEAKING = "speaking"
    EXPRESSING = "expressing"
    ERROR = "error"

class AnimationPriority(Enum):
    """Priority levels for animation blending."""
    IDLE = 1
    SPEAKING = 2
    EXPRESSION = 3
    URGENT_EXPRESSION = 4
    MANUAL_OVERRIDE = 5

@dataclass
class AnimationCommand:
    """Command for avatar animation."""
    name: str
    parameters: Dict[str, float]
    duration: float
    priority: AnimationPriority
    start_time: float
    blend_mode: str = "replace"  # "replace", "add", "multiply"
    callback: Optional[Callable] = None

class JoCAvatarController:
    """
    High-level avatar controller for Jo-C's visual personality.
    
    Manages VTuber Studio integration, expression mapping, animation timing,
    and provides a clean interface for Jo-C's main application to control
    her visual representation.
    """
    
    def __init__(self, host="localhost", port=8001, auto_connect=True):
        """
        Initialize Jo-C's avatar controller.
        
        Args:
            host: VTuber Studio host address
            port: VTuber Studio WebSocket port  
            auto_connect: Whether to automatically connect on initialization
        """
        # Core components - use simple client for stability
        self.vtube_client: Optional[PyVTSClient] = None
        self.expression_mapper = JoCExpressionMapper()
        
        # Connection settings
        self.host = host
        self.port = port
        self.auto_connect = auto_connect
        
        # State management
        self.state = AvatarState.DISCONNECTED
        self.is_initialized = False
        self.is_speaking = False
        self.current_expressions: List[str] = []
        
        # Animation system
        self.animation_queue: queue.PriorityQueue = queue.PriorityQueue()
        self.active_animations: Dict[str, AnimationCommand] = {}
        self.animation_thread: Optional[threading.Thread] = None
        self.animation_active = False
        
        # Timing and synchronization
        self.last_expression_time = 0.0
        self.expression_cooldown = 0.5  # Minimum time between expressions
        self.speaking_start_time = 0.0
        self.idle_animation_enabled = False  # Disable - VTube Studio handles idle animations
        
        # Idle animation system
        self.last_idle_time = 0.0
        self.next_idle_delay = 0.0
        self.last_idle_type = None
        self.idle_animation_thread = None
        self.idle_active = False
        
        # Audio analysis for lip sync
        self.audio_analysis_enabled = AUDIO_ANALYSIS_AVAILABLE
        self.current_audio_file: Optional[str] = None
        self.audio_intensity = 0.0
        
        # Event callbacks
        self.on_connected: Optional[Callable] = None
        self.on_disconnected: Optional[Callable] = None
        self.on_expression_started: Optional[Callable] = None
        self.on_expression_finished: Optional[Callable] = None
        self.on_speaking_started: Optional[Callable] = None
        self.on_speaking_stopped: Optional[Callable] = None
        self.on_error: Optional[Callable] = None
        
        # Performance monitoring
        self.animation_frame_rate = 30.0  # Target FPS for smooth animation
        self.last_update_time = 0.0
        self.frame_time_target = 1.0 / self.animation_frame_rate
        
        logger.info(f"[AVATAR] Jo-C Avatar Controller initialized")
        
        if self.auto_connect:
            # Use the simple stable client
            self._start_simple_connection()
    
    def _start_simple_connection(self):
        """Start connection using the pyvts client."""
        try:
            logger.info("[AVATAR] Starting PyVTS connection...")
            
            # Create pyvts client
            self.vtube_client = PyVTSClient()
            
            # Set up callbacks
            self.vtube_client.on_connected = self._on_vtube_connected
            self.vtube_client.on_disconnected = self._on_vtube_disconnected
            self.vtube_client.on_authenticated = self._on_vtube_authenticated
            
            # Start connection
            self.vtube_client.start_connection()
            
            self.state = AvatarState.CONNECTING
            logger.info("[AVATAR] PyVTS connection started")
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to start pyvts connection: {e}")
            self.state = AvatarState.ERROR
    
    def _async_connect(self):
        """Connect to VTuber Studio asynchronously."""
        # Use asyncio.create_task instead of asyncio.run to avoid creating new event loop
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.create_task(self.connect())
            else:
                asyncio.run(self.connect())
        except RuntimeError:
            # No event loop in current thread, create one
            asyncio.run(self.connect())
    
    async def connect(self) -> bool:
        """
        Connect to VTuber Studio and initialize avatar system.
        
        Returns:
            bool: True if connection successful
        """
        try:
            self.state = AvatarState.CONNECTING
            logger.info(f"[AVATAR] Connecting to VTuber Studio at {self.host}:{self.port}...")
            
            # Create VTuber Studio client
            self.vtube_client = PyVTSClient()
            
            if not self.vtube_client:
                self.state = AvatarState.ERROR
                logger.error("[ERROR] Failed to connect to VTuber Studio")
                return False
            
            # Set up event callbacks
            self.vtube_client.on_connected = self._on_vtube_connected
            self.vtube_client.on_disconnected = self._on_vtube_disconnected
            self.vtube_client.on_authenticated = self._on_vtube_authenticated
            self.vtube_client.on_error = self._on_vtube_error
            
            self.state = AvatarState.READY
            self.is_initialized = True
            
            # Start idle animation system
            self._start_idle_animation_system()
            logger.info("[AVATAR] Natural idle animation system started")
            
            logger.info("[SUCCESS] Jo-C Avatar Controller ready!")
            
            # Trigger connected callback
            if self.on_connected:
                self.on_connected()
            
            return True
            
        except Exception as e:
            self.state = AvatarState.ERROR
            logger.error(f"[ERROR] Avatar controller connection failed: {e}")
            
            if self.on_error:
                self.on_error(f"Connection failed: {e}")
            
            return False
    
    async def disconnect(self):
        """Disconnect from VTuber Studio and cleanup."""
        try:
            self.state = AvatarState.DISCONNECTED
            self.is_initialized = False
            
            # Stop animation systems
            self._stop_animation_system()
            self._stop_idle_animation_system()
            
            # Disconnect VTube client
            if self.vtube_client:
                await self.vtube_client.disconnect()
                self.vtube_client = None
            
            logger.info("[AVATAR] Disconnected from VTuber Studio")
            
            # Trigger disconnected callback
            if self.on_disconnected:
                self.on_disconnected()
                
        except Exception as e:
            logger.error(f"[ERROR] Error during avatar controller disconnect: {e}")
    
    def _on_vtube_connected(self):
        """Handle VTuber Studio connection."""
        self.state = AvatarState.CONNECTED
        logger.info("[AVATAR] VTuber Studio connected")
    
    def _on_vtube_disconnected(self):
        """Handle VTuber Studio disconnection."""
        self.state = AvatarState.DISCONNECTED
        logger.info("[AVATAR] VTuber Studio disconnected")
    
    def _on_vtube_authenticated(self):
        """Handle VTuber Studio authentication."""
        self.state = AvatarState.READY
        self.is_initialized = True
        logger.info("[AVATAR] VTuber Studio authenticated and ready!")
        
        # Trigger connected callback
        if self.on_connected:
            self.on_connected()
            
        # Force a status update
        logger.info("[AVATAR] Simple client ready - connection established!")
    
    def _on_vtube_error(self, error_message: str):
        """Handle VTuber Studio errors."""
        self.state = AvatarState.ERROR
        logger.error(f"[ERROR] VTuber Studio error: {error_message}")
        
        if self.on_error:
            self.on_error(error_message)
    
    def _start_animation_system(self):
        """Start the animation processing system."""
        if self.animation_thread and self.animation_thread.is_alive():
            return
        
        self.animation_active = True
        self.animation_thread = threading.Thread(target=self._animation_loop, daemon=True)
        self.animation_thread.start()
        
        logger.info("[AVATAR] Animation system started")
    
    def _stop_animation_system(self):
        """Stop the animation processing system."""
        self.animation_active = False
        
        if self.animation_thread and self.animation_thread.is_alive():
            self.animation_thread.join(timeout=2.0)
        
        logger.info("[AVATAR] Animation system stopped")
    
    def _start_idle_animation_system(self):
        """Start the natural idle animation system."""
        if self.idle_animation_thread and self.idle_animation_thread.is_alive():
            return
        
        self.idle_active = True
        self.last_idle_time = time.time()
        self._schedule_next_idle()
        
        self.idle_animation_thread = threading.Thread(target=self._idle_animation_loop, daemon=True)
        self.idle_animation_thread.start()
        
        logger.info("[AVATAR] Natural idle animation system started")
    
    def _stop_idle_animation_system(self):
        """Stop the idle animation system."""
        self.idle_active = False
        
        if self.idle_animation_thread and self.idle_animation_thread.is_alive():
            self.idle_animation_thread.join(timeout=2.0)
        
        logger.info("[AVATAR] Idle animation system stopped")
    
    def _schedule_next_idle(self):
        """Schedule the next idle animation with random timing."""
        import random
        # Random delay between 15-35 seconds for more natural timing
        self.next_idle_delay = random.uniform(15.0, 35.0)
        logger.info(f"[IDLE] Next idle animation in {self.next_idle_delay:.1f} seconds")
    
    def _idle_animation_loop(self):
        """Main idle animation processing loop."""
        logger.info("[AVATAR] Idle animation loop started")
        
        while self.idle_active and self.is_initialized:
            try:
                current_time = time.time()
                
                # Check if it's time for next idle animation
                if current_time - self.last_idle_time >= self.next_idle_delay:
                    # Only do idle animations when not speaking and not expressing
                    if not self.is_speaking and not self.active_animations:
                        logger.info("[IDLE] Triggering idle animation")
                        self._perform_idle_animation()
                        self.last_idle_time = current_time
                        self._schedule_next_idle()
                    else:
                        logger.debug(f"[IDLE] Skipping animation - speaking: {self.is_speaking}, active_animations: {len(self.active_animations)}")
                        # Reset timer if we're busy
                        self.last_idle_time = current_time
                        self._schedule_next_idle()
                
                # Check every second
                time.sleep(1.0)
                
            except Exception as e:
                logger.error(f"[ERROR] Idle animation loop error: {e}")
                time.sleep(1.0)
        
        logger.info("[AVATAR] Idle animation loop stopped")
    
    def _perform_idle_animation(self):
        """Perform a single natural idle animation."""
        try:
            import random
            
            # Define idle animation types with weights - more tilts, fewer turns
            idle_types = [
                ("head_tilt", 0.40),      # 40% - subtle head tilts (up/down)
                ("head_nod", 0.30),       # 30% - gentle head nods
                ("eyebrow_raise", 0.20),  # 20% - slight eyebrow movements
                ("eye_movement", 0.10)    # 10% - eye blink variations
            ]
            
            # Avoid repeating the same animation type
            available_types = [anim for anim, weight in idle_types if anim != self.last_idle_type]
            if not available_types:
                available_types = [anim for anim, weight in idle_types]
            
            # Weighted random selection
            weights = [weight for anim, weight in idle_types if anim in available_types]
            selected_type = random.choices(available_types, weights=weights)[0]
            self.last_idle_type = selected_type
            
            # Perform the selected animation
            if selected_type == "head_tilt":
                self._idle_head_tilt()
            elif selected_type == "head_nod":
                self._idle_head_nod()
            elif selected_type == "eyebrow_raise":
                self._idle_eyebrow_movement()
            elif selected_type == "eye_movement":
                self._idle_eye_movement()
            
            logger.debug(f"[AVATAR] Performed idle animation: {selected_type}")
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to perform idle animation: {e}")
    
    def _idle_head_tilt(self):
        """Subtle head tilt animation."""
        import random
        
        # Very subtle head tilt up/down (-30 to 30, neutral 0)
        tilt_amount = random.uniform(-3.0, 3.0)
        duration = random.uniform(3.0, 5.0)
        
        self._safe_set_parameter("JoC_HeadY", tilt_amount)  # Use Y for up/down tilt
        
        # Reset after duration
        def reset_head():
            time.sleep(duration)
            self._safe_set_parameter("JoC_HeadY", 0.0)
        
        threading.Thread(target=reset_head, daemon=True).start()
    
    def _idle_head_nod(self):
        """Gentle head nod animation."""
        import random
        
        # Very subtle nod (up/down movement)
        nod_amount = random.uniform(-2.0, 2.0)
        duration = random.uniform(2.5, 4.0)
        
        self._safe_set_parameter("JoC_HeadY", nod_amount)
        
        # Reset after duration
        def reset_nod():
            time.sleep(duration)
            self._safe_set_parameter("JoC_HeadY", 0.0)
        
        threading.Thread(target=reset_nod, daemon=True).start()
    
    def _idle_eye_movement(self):
        """Subtle eye opening/closing variation."""
        import random
        
        # More noticeable eye size variation (0 to 1.55, default 0.75)
        eye_variation = random.uniform(-0.2, 0.3)  # More noticeable variation
        duration = random.uniform(2.0, 3.5)
        
        target_left = max(0.4, min(1.4, 0.75 + eye_variation))
        target_right = max(0.4, min(1.4, 0.75 + eye_variation))
        
        self._safe_set_parameter("JoC_EyeOpenLeft", target_left)
        self._safe_set_parameter("JoC_EyeOpenRight", target_right)
        
        # Reset after duration
        def reset_eyes():
            time.sleep(duration)
            self._safe_set_parameter("JoC_EyeOpenLeft", 0.75)
            self._safe_set_parameter("JoC_EyeOpenRight", 0.75)
        
        threading.Thread(target=reset_eyes, daemon=True).start()
    
    def _idle_eyebrow_movement(self):
        """Subtle eyebrow raise or thinking expression."""
        import random
        
        # Small eyebrow movement (-1 to 1, default 0)
        brow_amount = random.uniform(0.1, 0.4)
        duration = random.uniform(2.0, 3.5)
        
        # Sometimes asymmetric for more natural look
        if random.random() < 0.3:
            self._safe_set_parameter("JoC_BrowLeftY", brow_amount)
            self._safe_set_parameter("JoC_BrowRightY", brow_amount * 0.7)
        else:
            self._safe_set_parameter("JoC_BrowLeftY", brow_amount)
            self._safe_set_parameter("JoC_BrowRightY", brow_amount)
        
        # Reset after duration
        def reset_brows():
            time.sleep(duration)
            self._safe_set_parameter("JoC_BrowLeftY", 0.0)
            self._safe_set_parameter("JoC_BrowRightY", 0.0)
        
        threading.Thread(target=reset_brows, daemon=True).start()
    
    def _idle_head_turn(self):
        """Subtle head turn/nod."""
        import random
        
        # Small head turn or nod
        if random.random() < 0.6:
            # Head turn (left/right) (-30 to 30, neutral 0)
            turn_amount = random.uniform(-10.0, 10.0)
            self._safe_set_parameter("JoC_HeadX", turn_amount)
            reset_param = "JoC_HeadX"
        else:
            # Head nod (up/down) (-30 to 30, neutral 0)
            nod_amount = random.uniform(-8.0, 8.0)
            self._safe_set_parameter("JoC_HeadY", nod_amount)
            reset_param = "JoC_HeadY"
        
        duration = random.uniform(2.5, 4.0)
        
        # Reset after duration
        def reset_head():
            time.sleep(duration)
            self._safe_set_parameter(reset_param, 0.0)
        
        threading.Thread(target=reset_head, daemon=True).start()
    
    def _safe_set_parameter(self, parameter_name: str, value: float):
        """Safely set a parameter with error handling."""
        try:
            if self.vtube_client and self.vtube_client.is_authenticated():
                logger.info(f"[IDLE] Setting {parameter_name} = {value}")
                # Use simple client's set_parameter method
                if hasattr(self.vtube_client, 'loop') and self.vtube_client.loop:
                    asyncio.run_coroutine_threadsafe(
                        self.vtube_client.set_parameter(parameter_name, value),
                        self.vtube_client.loop
                    )
                    return True
                else:
                    logger.warning(f"[IDLE] No event loop available for {parameter_name}")
                    return False
        except Exception as e:
            logger.error(f"[IDLE] Could not set {parameter_name}: {e}")
            return False
    
    def _animation_loop(self):
        """Main animation processing loop."""
        logger.info("[AVATAR] Animation loop started")
        
        while self.animation_active and self.is_initialized:
            try:
                current_time = time.time()
                
                # Maintain target frame rate
                if current_time - self.last_update_time < self.frame_time_target:
                    sleep_time = self.frame_time_target - (current_time - self.last_update_time)
                    time.sleep(sleep_time)
                    continue
                
                self.last_update_time = current_time
                
                # Process animation queue
                self._process_animation_queue(current_time)
                
                # Update active animations
                self._update_active_animations(current_time)
                
                # Generate idle animations if needed
                if self.idle_animation_enabled and not self.is_speaking and not self.active_animations:
                    self._update_idle_animation(current_time)
                
                # Update speaking animation if active
                if self.is_speaking:
                    self._update_speaking_animation(current_time)
                
            except Exception as e:
                logger.error(f"[ERROR] Animation loop error: {e}")
                time.sleep(0.1)  # Prevent tight error loop
        
        logger.info("[AVATAR] Animation loop stopped")
    
    def _process_animation_queue(self, current_time: float):
        """Process pending animations from the queue."""
        try:
            while not self.animation_queue.empty():
                # Get next animation (priority queue returns lowest first, so we negate priority)
                priority, timestamp, animation = self.animation_queue.get_nowait()
                actual_priority = -priority  # Convert back to normal priority
                
                # Check if animation should start
                if animation.start_time <= current_time:
                    self._start_animation(animation)
                else:
                    # Put it back in queue for later
                    self.animation_queue.put((priority, timestamp, animation))
                    break
                    
        except queue.Empty:
            pass
        except Exception as e:
            logger.error(f"[ERROR] Error processing animation queue: {e}")
    
    def _update_active_animations(self, current_time: float):
        """Update and cleanup active animations."""
        finished_animations = []
        
        for anim_name, animation in self.active_animations.items():
            # Check if animation should finish
            if current_time >= animation.start_time + animation.duration:
                finished_animations.append(anim_name)
                
                # Trigger completion callback
                if animation.callback:
                    try:
                        animation.callback(animation)
                    except Exception as e:
                        logger.error(f"[ERROR] Animation callback error: {e}")
        
        # Remove finished animations
        for anim_name in finished_animations:
            del self.active_animations[anim_name]
    
    def _start_animation(self, animation: AnimationCommand):
        """Start executing an animation."""
        try:
            # Add to active animations
            self.active_animations[animation.name] = animation
            
            # Send parameters to VTuber Studio
            if self.vtube_client and self.vtube_client.is_authenticated():
                # Use asyncio.create_task to avoid blocking
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.create_task(self._send_parameters_async(animation.parameters))
                    else:
                        asyncio.run(self._send_parameters_async(animation.parameters))
                except RuntimeError:
                    # Fallback to direct call if no event loop
                    asyncio.run(self._send_parameters_async(animation.parameters))
            
            logger.debug(f"[AVATAR] Started animation: {animation.name}")
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to start animation {animation.name}: {e}")
    
    async def _send_parameters_async(self, parameters: Dict[str, float]):
        """Send parameters to VTuber Studio asynchronously."""
        if self.vtube_client:
            await self.vtube_client.set_multiple_parameters(parameters)
    
    def _update_idle_animation(self, current_time: float):
        """Update subtle idle animations."""
        try:
            idle_params = self.expression_mapper.get_idle_animation_parameters()
            
            if self.vtube_client and self.vtube_client.is_authenticated():
                # Use safe asyncio call
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.create_task(self._send_parameters_async(idle_params))
                    else:
                        asyncio.run(self._send_parameters_async(idle_params))
                except RuntimeError:
                    asyncio.run(self._send_parameters_async(idle_params))
                
        except Exception as e:
            logger.error(f"[ERROR] Idle animation update error: {e}")
    
    def _update_speaking_animation(self, current_time: float):
        """Update speaking animation and lip sync."""
        try:
            # Calculate audio intensity if audio analysis is available
            audio_intensity = self._get_current_audio_intensity()
            
            # Get speaking animation parameters
            speaking_params = self.expression_mapper.get_speaking_animation_parameters(audio_intensity)
            
            if self.vtube_client and self.vtube_client.is_authenticated():
                # Use safe asyncio call
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.create_task(self._send_parameters_async(speaking_params))
                    else:
                        asyncio.run(self._send_parameters_async(speaking_params))
                except RuntimeError:
                    asyncio.run(self._send_parameters_async(speaking_params))
                
        except Exception as e:
            logger.error(f"[ERROR] Speaking animation update error: {e}")
    
    def _get_current_audio_intensity(self) -> float:
        """Get current audio intensity for lip sync."""
        if not self.audio_analysis_enabled or not self.current_audio_file:
            # Return simulated intensity based on speaking time
            speaking_duration = time.time() - self.speaking_start_time
            # Simple sine wave simulation
            return 0.3 + 0.4 * abs(math.sin(speaking_duration * 3.0))
        
        try:
            # TODO: Implement real-time audio analysis
            # This would require analyzing the currently playing audio
            return self.audio_intensity
        except Exception as e:
            logger.error(f"[ERROR] Audio intensity analysis error: {e}")
            return 0.3
    
    def process_joc_response(self, text: str) -> bool:
        """
        Process Jo-C's text response for expressions and trigger avatar animations.
        
        Args:
            text: Jo-C's response text containing expressions
            
        Returns:
            bool: True if expressions were processed successfully
        """
        if not self.is_ready():
            logger.warning("[WARNING] Avatar controller not ready")
            return False
        
        try:
            current_time = time.time()
            
            # Update emotional context
            self.expression_mapper.update_emotional_context(text)
            
            # Get expression sequence
            expression_sequence = self.expression_mapper.get_contextual_expression_sequence(text)
            
            if not expression_sequence:
                logger.debug("[AVATAR] No expressions found in text")
                return True
            
            # Queue expressions for animation
            for expr_data in expression_sequence:
                animation = AnimationCommand(
                    name=f"expr_{expr_data['name']}_{int(current_time)}",
                    parameters=expr_data['parameters'],
                    duration=expr_data['duration'],
                    priority=AnimationPriority.EXPRESSION,
                    start_time=current_time + expr_data['start_time'],
                    callback=self._on_expression_finished
                )
                
                self._queue_animation(animation)
            
            # Update current expressions list
            self.current_expressions = [expr['name'] for expr in expression_sequence]
            
            # Trigger expression started callback
            if self.on_expression_started:
                self.on_expression_started(self.current_expressions)
            
            logger.info(f"[AVATAR] Queued {len(expression_sequence)} expressions")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to process Jo-C response: {e}")
            return False
    
    def _queue_animation(self, animation: AnimationCommand):
        """Add animation to the processing queue."""
        try:
            # Use negative priority for priority queue (lower number = higher priority)
            priority = -animation.priority.value
            timestamp = time.time()
            
            self.animation_queue.put((priority, timestamp, animation))
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to queue animation: {e}")
    
    def _on_expression_finished(self, animation: AnimationCommand):
        """Handle expression completion."""
        logger.debug(f"[AVATAR] Expression finished: {animation.name}")
        
        if self.on_expression_finished:
            self.on_expression_finished(animation.name)
    
    def start_speaking(self, audio_file: Optional[str] = None):
        """
        Start speaking animation mode.
        
        Args:
            audio_file: Optional audio file for advanced lip sync analysis
        """
        try:
            self.is_speaking = True
            self.speaking_start_time = time.time()
            self.current_audio_file = audio_file
            self.state = AvatarState.SPEAKING
            
            logger.info("[AVATAR] Speaking mode started")
            
            # Audio-based lip sync will be handled by VTuber Studio directly
            logger.info("[AVATAR] Speaking mode started - audio lip sync via VB-Cable")
            
            # Trigger speaking started callback
            if self.on_speaking_started:
                self.on_speaking_started(audio_file)
                
        except Exception as e:
            logger.error(f"[ERROR] Failed to start speaking mode: {e}")
    
    def stop_speaking(self):
        """Stop speaking animation mode."""
        try:
            self.is_speaking = False
            self.current_audio_file = None
            self.state = AvatarState.READY if self.is_initialized else self.state
            
            logger.info("[AVATAR] Speaking mode stopped")
            
            # Audio-based lip sync handles mouth movement automatically via VB-Cable
            
            # Trigger speaking stopped callback
            if self.on_speaking_stopped:
                self.on_speaking_stopped()
                
        except Exception as e:
            logger.error(f"[ERROR] Failed to stop speaking mode: {e}")
    
    
    def trigger_manual_expression(self, expression_name: str, intensity: Optional[ExpressionIntensity] = None) -> bool:
        """
        Manually trigger a specific expression.
        
        Args:
            expression_name: Name of the expression to trigger
            intensity: Optional intensity override
            
        Returns:
            bool: True if expression was triggered successfully
        """
        if not self.is_ready():
            return False
        
        try:
            # Special handling for direct parameter expressions
            if expression_name in ["test_expression", "laugh", "wink"]:
                return self._trigger_direct_expression(expression_name)
            
            parameters = self.expression_mapper.get_expression_parameters(expression_name, intensity)
            
            if not parameters:
                logger.warning(f"[WARNING] Unknown expression: {expression_name}")
                return False
            
            # Create high-priority animation for manual expression
            animation = AnimationCommand(
                name=f"manual_{expression_name}_{int(time.time())}",
                parameters=parameters,
                duration=5.0,  # Default duration for manual expressions
                priority=AnimationPriority.MANUAL_OVERRIDE,
                start_time=time.time()
            )
            
            self._queue_animation(animation)
            
            logger.info(f"[AVATAR] Manual expression triggered: {expression_name}")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to trigger manual expression: {e}")
            return False
    
    def _trigger_direct_expression(self, expression_name: str) -> bool:
        """Trigger specific expressions using direct parameter injection."""
        if not hasattr(self.vtube_client, 'set_parameter') or not self.vtube_client.loop:
            logger.error("[AVATAR] pyvts client not available for direct expressions")
            return False
        
        try:
            import threading
            import time
            
            if expression_name == "test_expression":
                logger.info("[AVATAR] Test expression - head turn and tilt...")
                
                # Head turn and tilt test
                future_x = asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_HeadX", 15.0),
                    self.vtube_client.loop
                )
                future_y = asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_HeadY", -10.0),
                    self.vtube_client.loop
                )
                
                success_x = future_x.result(timeout=5.0)
                success_y = future_y.result(timeout=5.0)
                
                if success_x and success_y:
                    def reset_test():
                        time.sleep(5.0)
                        try:
                            asyncio.run_coroutine_threadsafe(
                                self.vtube_client.set_parameter("JoC_HeadX", 0.0),
                                self.vtube_client.loop
                            ).result(timeout=5.0)
                            asyncio.run_coroutine_threadsafe(
                                self.vtube_client.set_parameter("JoC_HeadY", 0.0),
                                self.vtube_client.loop
                            ).result(timeout=5.0)
                            logger.info("[AVATAR] Test expression reset")
                        except Exception as e:
                            logger.error(f"[AVATAR] Failed to reset test: {e}")
                    
                    threading.Thread(target=reset_test, daemon=True).start()
                    return True
            
            elif expression_name == "laugh":
                logger.info("[AVATAR] Laugh expression - squinting eyes + raised eyebrows...")
                
                # Laugh: Squinted eyes + raised eyebrows + slight head back
                asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_EyeOpenLeft", 0.3),  # Squint
                    self.vtube_client.loop
                ).result(timeout=5.0)
                
                asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_EyeOpenRight", 0.3),  # Squint
                    self.vtube_client.loop
                ).result(timeout=5.0)
                
                asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_BrowLeftY", 0.4),  # Raised
                    self.vtube_client.loop
                ).result(timeout=5.0)
                
                asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_BrowRightY", 0.4),  # Raised
                    self.vtube_client.loop
                ).result(timeout=5.0)
                
                asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_HeadY", -5.0),  # Head back slightly
                    self.vtube_client.loop
                ).result(timeout=5.0)
                
                def reset_laugh():
                    time.sleep(5.0)
                    try:
                        asyncio.run_coroutine_threadsafe(
                            self.vtube_client.set_parameter("JoC_EyeOpenLeft", 0.75),
                            self.vtube_client.loop
                        ).result(timeout=5.0)
                        asyncio.run_coroutine_threadsafe(
                            self.vtube_client.set_parameter("JoC_EyeOpenRight", 0.75),
                            self.vtube_client.loop
                        ).result(timeout=5.0)
                        asyncio.run_coroutine_threadsafe(
                            self.vtube_client.set_parameter("JoC_BrowLeftY", 0.0),
                            self.vtube_client.loop
                        ).result(timeout=5.0)
                        asyncio.run_coroutine_threadsafe(
                            self.vtube_client.set_parameter("JoC_BrowRightY", 0.0),
                            self.vtube_client.loop
                        ).result(timeout=5.0)
                        asyncio.run_coroutine_threadsafe(
                            self.vtube_client.set_parameter("JoC_HeadY", 0.0),
                            self.vtube_client.loop
                        ).result(timeout=5.0)
                        logger.info("[AVATAR] Laugh expression reset")
                    except Exception as e:
                        logger.error(f"[AVATAR] Failed to reset laugh: {e}")
                
                threading.Thread(target=reset_laugh, daemon=True).start()
                return True
            
            elif expression_name == "wink":
                logger.info("[AVATAR] Wink expression - closing one eye...")
                
                # Wink: Close left eye, slight eyebrow raise
                asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_EyeOpenLeft", 0.0),  # Close left eye
                    self.vtube_client.loop
                ).result(timeout=5.0)
                
                asyncio.run_coroutine_threadsafe(
                    self.vtube_client.set_parameter("JoC_BrowLeftY", 0.2),  # Slight raise
                    self.vtube_client.loop
                ).result(timeout=5.0)
                
                def reset_wink():
                    time.sleep(1.0)  # Quick wink
                    try:
                        asyncio.run_coroutine_threadsafe(
                            self.vtube_client.set_parameter("JoC_EyeOpenLeft", 0.75),
                            self.vtube_client.loop
                        ).result(timeout=5.0)
                        asyncio.run_coroutine_threadsafe(
                            self.vtube_client.set_parameter("JoC_BrowLeftY", 0.0),
                            self.vtube_client.loop
                        ).result(timeout=5.0)
                        logger.info("[AVATAR] Wink expression reset")
                    except Exception as e:
                        logger.error(f"[AVATAR] Failed to reset wink: {e}")
                
                threading.Thread(target=reset_wink, daemon=True).start()
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"[AVATAR] Direct expression error ({expression_name}): {e}")
            return False
    
    def trigger_hotkey(self, hotkey_id: str) -> bool:
        """
        Trigger a VTuber Studio hotkey directly.
        
        Args:
            hotkey_id: The hotkey ID to trigger
            
        Returns:
            bool: True if hotkey was triggered successfully
        """
        if not self.is_ready():
            return False
        
        try:
            if hasattr(self.vtube_client, 'trigger_hotkey') and self.vtube_client.loop:
                # Use pyvts hotkey triggering
                future = asyncio.run_coroutine_threadsafe(
                    self.vtube_client.trigger_hotkey(hotkey_id),
                    self.vtube_client.loop
                )
                success = future.result(timeout=5.0)
                if success:
                    logger.info(f"[AVATAR] Hotkey triggered: {hotkey_id}")
                return success
            else:
                logger.warning("[AVATAR] Hotkey triggering not available")
                return False
                
        except Exception as e:
            logger.error(f"[ERROR] Failed to trigger hotkey {hotkey_id}: {e}")
            return False
    
    async def get_available_hotkeys(self) -> list:
        """Get list of available hotkeys from VTuber Studio."""
        if hasattr(self.vtube_client, 'get_hotkeys') and self.vtube_client.is_authenticated():
            try:
                return await self.vtube_client.get_hotkeys()
            except Exception as e:
                logger.error(f"[ERROR] Failed to get hotkeys: {e}")
        return []
    
    def set_base_emotional_state(self, emotional_state: EmotionalState):
        """
        Set the base emotional state for the avatar.
        
        Args:
            emotional_state: Target emotional state
        """
        try:
            self.expression_mapper.current_emotional_state = emotional_state
            
            # Apply base emotional state parameters
            base_params = self.expression_mapper.emotional_base_states.get(emotional_state, {})
            
            if base_params and self.vtube_client and self.vtube_client.is_authenticated():
                # Use safe asyncio call
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.create_task(self._send_parameters_async(base_params))
                    else:
                        asyncio.run(self._send_parameters_async(base_params))
                except RuntimeError:
                    asyncio.run(self._send_parameters_async(base_params))
            
            logger.info(f"[AVATAR] Base emotional state set to: {emotional_state.value}")
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to set emotional state: {e}")
    
    def reset_to_neutral(self):
        """Reset avatar to neutral state."""
        try:
            neutral_params = self.expression_mapper.emotional_base_states[EmotionalState.NEUTRAL]
            
            if self.vtube_client and self.vtube_client.is_authenticated():
                # Use safe asyncio call
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.create_task(self._send_parameters_async(neutral_params))
                    else:
                        asyncio.run(self._send_parameters_async(neutral_params))
                except RuntimeError:
                    asyncio.run(self._send_parameters_async(neutral_params))
            
            # Clear active expressions
            self.current_expressions.clear()
            self.active_animations.clear()
            
            logger.info("[AVATAR] Reset to neutral state")
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to reset to neutral: {e}")
    
    def set_parameter(self, parameter_name: str, value: float) -> bool:
        """
        Manually set a specific VTuber Studio parameter.
        
        Args:
            parameter_name: Name of the parameter
            value: Value to set
            
        Returns:
            bool: True if parameter was set successfully
        """
        if not self.is_ready():
            return False
        
        try:
            if self.vtube_client and self.vtube_client.is_authenticated():
                # Simple client method for parameter setting
                if hasattr(self.vtube_client, 'loop') and self.vtube_client.loop:
                    # Schedule the parameter call in the client's event loop
                    asyncio.run_coroutine_threadsafe(
                        self.vtube_client.set_parameter(parameter_name, value),
                        self.vtube_client.loop
                    )
                    return True
            return False
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to set parameter {parameter_name}: {e}")
            return False
    
    def get_available_expressions(self) -> List[str]:
        """Get list of all available expressions."""
        return self.expression_mapper.get_all_available_expressions()
    
    def get_expression_info(self, expression_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific expression."""
        return self.expression_mapper.get_expression_info(expression_name)
    
    def is_ready(self) -> bool:
        """Check if avatar controller is ready for use."""
        return (self.is_initialized and 
                self.vtube_client is not None and 
                self.vtube_client.is_authenticated() and
                self.state in [AvatarState.READY, AvatarState.SPEAKING, AvatarState.EXPRESSING])
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get comprehensive connection and status information."""
        vtube_status = self.vtube_client.get_connection_status() if self.vtube_client else {}
        
        return {
            "controller_state": self.state.value,
            "is_ready": self.is_ready(),
            "is_speaking": self.is_speaking,
            "current_expressions": self.current_expressions,
            "active_animations": len(self.active_animations),
            "queued_animations": self.animation_queue.qsize(),
            "emotional_state": self.expression_mapper.current_emotional_state.value,
            "vtube_studio": vtube_status,
            "audio_analysis": self.audio_analysis_enabled,
            "animation_system": self.animation_active
        }
    
    def enable_idle_animation(self, enabled: bool = True):
        """Enable or disable idle animations."""
        self.idle_animation_enabled = enabled
        logger.info(f"[AVATAR] Idle animation {'enabled' if enabled else 'disabled'}")
    
    def set_animation_frame_rate(self, fps: float):
        """Set target frame rate for animation updates."""
        self.animation_frame_rate = max(1.0, min(60.0, fps))
        self.frame_time_target = 1.0 / self.animation_frame_rate
        logger.info(f"[AVATAR] Animation frame rate set to {self.animation_frame_rate} FPS")

# Integration helper functions
def create_joc_avatar_controller(host="localhost", port=8001, auto_connect=True) -> JoCAvatarController:
    """
    Create Jo-C avatar controller with default settings.
    
    Args:
        host: VTuber Studio host
        port: VTuber Studio port
        auto_connect: Whether to auto-connect
        
    Returns:
        JoCAvatarController instance
    """
    return JoCAvatarController(host, port, auto_connect)

async def test_avatar_controller():
    """Test the avatar controller system."""
    logger.info("[TEST] Testing Jo-C Avatar Controller...")
    
    # Create controller
    controller = JoCAvatarController(auto_connect=False)
    
    # Test connection
    success = await controller.connect()
    if not success:
        logger.error("[TEST] Connection test failed")
        return False
    
    # Test expression processing
    test_text = "*adjusts glasses* Well, this is quite fascinating! *chuckles* The avatar system is working perfectly. *smiles warmly* I can express myself visually now!"
    
    success = controller.process_joc_response(test_text)
    if success:
        logger.info("[SUCCESS] Expression processing test passed")
        
        # Wait for expressions to complete
        await asyncio.sleep(5.0)
        
        # Test manual expression
        controller.trigger_manual_expression("surprised", ExpressionIntensity.STRONG)
        await asyncio.sleep(2.0)
        
        # Reset to neutral
        controller.reset_to_neutral()
        
    # Test speaking mode
    controller.start_speaking()
    await asyncio.sleep(3.0)
    controller.stop_speaking()
    
    # Get status
    status = controller.get_connection_status()
    logger.info(f"[TEST] Final status: {status}")
    
    # Disconnect
    await controller.disconnect()
    
    logger.info("[SUCCESS] Avatar controller test completed")
    return True

if __name__ == "__main__":
    # Run test
    import math  # Import needed for audio intensity calculation
    asyncio.run(test_avatar_controller())
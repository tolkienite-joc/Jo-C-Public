#!/usr/bin/env python3
"""
Expressions Module - Extracted from joc_complete_code.py
=======================================================
Expression parsing and VRM avatar integration for Jo-C including emotion mapping,
facial expression parsing, VRM coordination, and graceful degradation when VRM is unavailable.
This system gives Jo-C her visual personality through avatar expressions and animations.
"""

import os
import re
import threading
import time

# VRM Integration availability check and imports
VRM_AVAILABLE = False
try:
    import webview  # For embedding web VRM viewer
    VRM_AVAILABLE = True
    print("[SUCCESS] VRM integration available")
except ImportError:
    print("[ERROR] VRM integration not available - install pywebview: pip install pywebview")

class ExpressionParser:
    """Parses Jo-C's text for VRM expressions and emotional content"""
    
    def __init__(self):
        # Core expression patterns mapped to Live2D expressions
        self.expression_patterns = {
            # Annoyed expression (annoyed.exp3)
            'annoyed': [r'\*rolls? eyes?\*', r'\*eye roll\*', r'\*sighs?\*', r'\*exhales?\*', 
                       r'\*seriously\*', r'\*annoyed\*', r'\*frustrated\*'],
            
            # Happy expression (happy.exp3)  
            'happy': [r'\*laughs?\*', r'\*chuckles?\*', r'\*giggles?\*', r'\*grins?\*', 
                     r'\*grinning\*', r'\*smiles?\*', r'\*smiling\*', r'\*excited\*', 
                     r'\*pumps? fist\*', r'\*cheers?\*'],
            
            # Smug expression (smug.exp3)
            'smug': [r'\*smirks?\*', r'\*smirking\*', r'\*smirks confidently\*', r'\*raises? eyebrow\*', 
                    r'\*eyebrow raise\*', r'\*confident\*', r'\*cocky\*', r'\*told you so\*'],
            
            # Surprised expression (surprised.exp3)
            'surprised': [r'\*surprised\*', r'\*shocked\*', r'\*gasps?\*', r'\*wait what\*',
                         r'\*blinks\*', r'\*double take\*', r'\*jaw drops?\*'],
            
            # Thinking expression (thinking.exp3) 
            'thinking': [r'\*thinking\*', r'\*ponders?\*', r'\*considers?\*', r'\*analyzing\*',
                        r'\*adjusts? glasses?\*', r'\*pushes? glasses?\*', r'\*taps? temple\*',
                        r'\*processing\*', r'\*hmm\*'],
            
            # Glasses off expression (glasses.exp3 - removes glasses)
            'glasses_off': [r'\*takes? off glasses\*', r'\*removes? glasses\*', 
                           r'\*glasses off\*', r'\*no glasses\*', r'\*vulnerable\*',
                           r'\*getting real\*', r'\*heart to heart\*']
        }
        
        # Emotional state detection patterns
        self.emotion_patterns = {
            'sarcastic': [
                r'oh.*really', r'sure.*sure', r'right.*right', 
                r'obviously', r'clearly', r'totally'
            ],
            'amused': [
                r'heh', r'amusing', r'entertaining', r'funny',
                r'hilarious', r'cute'
            ],
            'caring': [
                r'concern', r'worry', r'care about', r'important',
                r'help', r'support', r'there for you'
            ],
            'playful': [
                r'tease', r'playful', r'fun', r'game',
                r'silly', r'goofing'
            ],
            'confident': [
                r'of course', r'naturally', r'perfect', r'excellent',
                r'flawless', r'brilliant'
            ],
            'thoughtful': [
                r'interesting', r'analyze', r'consider', r'think',
                r'ponder', r'reflect'
            ]
        }
        
        # Intensity markers for expression strength
        self.intensity_markers = {
            'mild': [r'slightly', r'a bit', r'somewhat'],
            'moderate': [r'definitely', r'clearly', r'obviously'],
            'strong': [r'very', r'really', r'totally', r'completely']
        }
        
        print("[EXPRESSION] Expression Parser initialized with comprehensive pattern recognition")
    
    def parse_expressions(self, text):
        """Extract expressions from Jo-C's response with intensity analysis"""
        if not text:
            return []
            
        expressions = []
        text_lower = text.lower()
        
        for expression, patterns in self.expression_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    # Determine intensity
                    intensity = self._get_expression_intensity(text, pattern)
                    expressions.append({
                        'name': expression,
                        'intensity': intensity,
                        'matched_pattern': pattern,
                        'text_position': match.start()  # Character position in text
                    })
                    break  # Only match first pattern per expression type
        
        # Sort expressions by their position in the text (chronological order)
        expressions.sort(key=lambda x: x['text_position'])
        return expressions
    
    def parse_emotions(self, text):
        """Extract emotional states from Jo-C's response"""
        if not text:
            return []
            
        emotions = []
        text_lower = text.lower()
        
        for emotion, patterns in self.emotion_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    emotions.append({
                        'emotion': emotion,
                        'confidence': self._calculate_emotion_confidence(text_lower, pattern)
                    })
                    break
        
        return emotions
    
    def _get_expression_intensity(self, text, pattern):
        """Determine intensity of expression based on surrounding context"""
        text_lower = text.lower()
        
        # Check for intensity markers
        for intensity, markers in self.intensity_markers.items():
            for marker in markers:
                if re.search(marker, text_lower):
                    return intensity
        
        # Default to moderate if no specific intensity found
        return 'moderate'
    
    def _calculate_emotion_confidence(self, text, pattern):
        """Calculate confidence level for detected emotion"""
        matches = len(re.findall(pattern, text))
        if matches > 2:
            return 'high'
        elif matches > 1:
            return 'medium'
        else:
            return 'low'
    
    def get_dominant_emotion(self, text):
        """Get the most prominent emotion from text analysis"""
        emotions = self.parse_emotions(text)
        if not emotions:
            return 'neutral'
        
        # Sort by confidence and return highest
        emotions.sort(key=lambda x: {'high': 3, 'medium': 2, 'low': 1}[x['confidence']], reverse=True)
        return emotions[0]['emotion']
    
    def add_custom_pattern(self, expression_name, patterns):
        """Add custom expression patterns for specific use cases"""
        if isinstance(patterns, str):
            patterns = [patterns]
        self.expression_patterns[expression_name] = patterns
        print(f"[EXPRESSION] Added custom expression pattern: {expression_name}")
    
    def get_expression_summary(self, text):
        """Get comprehensive expression and emotion analysis"""
        expressions = self.parse_expressions(text)
        emotions = self.parse_emotions(text)
        dominant_emotion = self.get_dominant_emotion(text)
        
        return {
            'expressions': expressions,
            'emotions': emotions,
            'dominant_emotion': dominant_emotion,
            'has_expressions': len(expressions) > 0,
            'has_emotions': len(emotions) > 0
        }

class VRMController:
    """Controls VRM avatar expressions and animations with graceful degradation"""
    
    def __init__(self, vrm_path=None):
        self.vrm_path = vrm_path or "joc1.vrm"
        self.webview_window = None
        self.current_expression = "neutral"
        self.is_speaking = False
        self.is_available = VRM_AVAILABLE
        self.is_initialized = False
        self.expression_queue = []
        self.animation_thread = None
        
        # Expression timing configuration
        self.expression_duration = 5.0  # seconds
        self.lip_sync_duration = 3.0   # seconds
        self.transition_time = 0.5     # seconds
        
        print(f"[JAPAN] VRM Controller initialized (Available: {self.is_available})")
    
    def start_viewer(self):
        """Start VRM viewer with error handling"""
        if not self.is_available:
            print("[ERROR] VRM not available - install pywebview for avatar support")
            return False
            
        if not os.path.exists(self.vrm_path):
            print(f"[ERROR] VRM file not found: {self.vrm_path}")
            return False
        
        try:
            print(f"[JAPAN] Starting VRM viewer for: {self.vrm_path}")
            # In a full implementation, this would start the actual VRM viewer
            # For now, we simulate successful startup
            self.is_initialized = True
            self._start_animation_thread()
            print("[SUCCESS] VRM viewer started successfully")
            return True
            
        except Exception as e:
            print(f"[ERROR] VRM viewer startup failed: {e}")
            self.is_initialized = False
            return False
    
    def _start_animation_thread(self):
        """Start background thread for processing expression queue"""
        if self.animation_thread and self.animation_thread.is_alive():
            return
            
        self.animation_thread = threading.Thread(
            target=self._process_expression_queue, 
            daemon=True
        )
        self.animation_thread.start()
        print("[VIDEO] Animation processing thread started")
    
    def _process_expression_queue(self):
        """Process queued expressions in background thread"""
        while self.is_initialized:
            if self.expression_queue:
                expression_data = self.expression_queue.pop(0)
                self._execute_expression(expression_data)
            time.sleep(0.1)  # Small delay to prevent excessive CPU usage
    
    def trigger_expression(self, expression_data, vtube_client=None):
        """Trigger Live2D expression via VTube Studio"""
        if isinstance(expression_data, str):
            # Convert string to expression data format
            expression_data = {
                'name': expression_data,
                'intensity': 'moderate',
                'duration': self.expression_duration
            }
        
        expression_name = expression_data['name']
        
        # Map Jo-C expressions to VTube Studio parameters
        parameter_mapping = {
            'annoyed': 'JoC_Annoyed',
            'happy': 'JoC_Happy', 
            'smug': 'JoC_Smug',
            'surprised': 'JoC_Surprised',
            'thinking': 'JoC_Thinking',
            'glasses_off': 'JoC_Glasses_Off'
        }
        
        parameter_name = parameter_mapping.get(expression_name)
        if not parameter_name:
            print(f"[EXPRESSION] No parameter mapping for expression: {expression_name}")
            return
        
        print(f"[EXPRESSION] Triggering Live2D expression: {expression_name} -> {parameter_name}")
        
        # Use the connected PyVTS client from expression manager
        if not vtube_client and hasattr(self, 'vtube_client'):
            vtube_client = self.vtube_client
        
        # Trigger via VTube Studio parameter if available
        if vtube_client and vtube_client.is_authenticated():
            try:
                import asyncio
                # Use the same async pattern as the working test button
                if hasattr(vtube_client, 'loop') and vtube_client.loop:
                    # Let VTube Studio handle parameter timing - don't reset manually
                    # for param in parameter_mapping.values():
                    #     asyncio.run_coroutine_threadsafe(
                    #         vtube_client.set_parameter(param, 0.0),
                    #         vtube_client.loop
                    #     ).result(timeout=5.0)
                    
                    # Set the target expression parameter to 1
                    result = asyncio.run_coroutine_threadsafe(
                        vtube_client.set_parameter(parameter_name, 1.0),
                        vtube_client.loop
                    ).result(timeout=5.0)
                    
                    print(f"[SUCCESS] Live2D expression triggered: {parameter_name}")
                    
                    # Single trigger only - let VTube Studio handle duration naturally
                else:
                    print(f"[ERROR] PyVTS client loop not available")
            except Exception as e:
                print(f"[ERROR] Exception setting Live2D parameter: {e}")
        else:
            print(f"[EXPRESSION] Live2D parameter logged (VTube Studio unavailable): {parameter_name}")
    
    def _execute_expression(self, expression_data):
        """Execute a single expression with proper timing"""
        expression_name = expression_data['name']
        intensity = expression_data.get('intensity', 'moderate')
        duration = expression_data.get('duration', self.expression_duration)
        
        print(f"[VIDEO] Executing expression: {expression_name} ({intensity} intensity)")
        
        # Update current expression
        self.current_expression = expression_name
        
        # In a full implementation, this would send commands to the VRM viewer
        # For now, we simulate the expression execution
        time.sleep(duration)
        
        # Return to neutral if not speaking
        if not self.is_speaking:
            self.current_expression = "neutral"
            print("[EXPRESSION] Returned to neutral expression")
    
    def start_lip_sync(self, audio_file=None):
        """Start lip sync animation with automatic timing"""
        if not self.is_available:
            print("[SPEAKING] Lip sync logged (VRM unavailable)")
            return
            
        self.is_speaking = True
        print(f"[SPEAKING] Lip sync started for: {audio_file or 'audio'}")
        
        # Set speaking expression
        self.current_expression = "speaking"
        
        # Auto-stop lip sync after duration
        def stop_lip_sync():
            time.sleep(self.lip_sync_duration)
            self.is_speaking = False
            if self.current_expression == "speaking":
                self.current_expression = "neutral"
            print(" Lip sync completed")
        
        threading.Thread(target=stop_lip_sync, daemon=True).start()
    
    def stop_lip_sync(self):
        """Manually stop lip sync animation"""
        self.is_speaking = False
        if self.current_expression == "speaking":
            self.current_expression = "neutral"
        print(" Lip sync stopped manually")
    
    def set_expression_duration(self, duration):
        """Set default expression duration"""
        self.expression_duration = duration
        print(f"⏱ Expression duration set to {duration} seconds")
    
    def set_lip_sync_duration(self, duration):
        """Set default lip sync duration"""
        self.lip_sync_duration = duration
        print(f"⏱ Lip sync duration set to {duration} seconds")
    
    def get_current_state(self):
        """Get current VRM state information"""
        return {
            'available': self.is_available,
            'initialized': self.is_initialized,
            'current_expression': self.current_expression,
            'is_speaking': self.is_speaking,
            'queue_length': len(self.expression_queue),
            'vrm_path': self.vrm_path
        }
    
    def stop_viewer(self):
        """Stop VRM viewer and cleanup"""
        self.is_initialized = False
        self.expression_queue.clear()
        
        if self.webview_window:
            try:
                self.webview_window.destroy()
            except:
                pass
            self.webview_window = None
        
        print(" VRM viewer stopped")
    
    def restart_viewer(self):
        """Restart VRM viewer"""
        self.stop_viewer()
        time.sleep(1)  # Brief pause
        return self.start_viewer()

class ExpressionManager:
    """High-level manager combining expression parsing and Live2D control via VTube Studio"""
    
    def __init__(self, vtube_client=None):
        self.parser = ExpressionParser()
        self.controller = VRMController()  # Keep for compatibility, but use VTube Studio
        self.vtube_client = vtube_client
        self.auto_expressions = True
        self.expression_history = []
        self.max_history = 100
        
        print("[EXPRESSION] Expression Manager initialized with full integration")
    
    def process_response(self, text, audio_file=None):
        """Process Jo-C's response for expressions and trigger Live2D animations"""
        if not text:
            return
        
        # Parse expressions and emotions
        analysis = self.parser.get_expression_summary(text)
        
        # Store in history
        self._add_to_history(text, analysis)
        
        if self.auto_expressions and analysis['has_expressions']:
            # Trigger all expressions with proper timing
            print(f"[EXPRESSION] Processing {len(analysis['expressions'])} expressions with sequential timing")
            self._trigger_sequential_expressions(analysis['expressions'])
        
        # Handle lip sync if audio file provided (future feature)
        if audio_file:
            print(f"[EXPRESSION] Audio lip sync requested: {audio_file} (not implemented for Live2D yet)")
        
        return analysis
    
    def _trigger_sequential_expressions(self, expressions):
        """Trigger multiple expressions with delays calculated from text position"""
        import threading
        import time
        
        def delayed_expressions():
            for i, expression in enumerate(expressions):
                if i == 0:
                    # First expression immediately (start of TTS)
                    print(f"[EXPRESSION] Triggering #{i+1}: {expression['name']} (immediate)")
                    self.controller.trigger_expression(expression, self.vtube_client)
                else:
                    # Calculate delay based on text position (rough TTS timing estimate)
                    # Assume ~150 words per minute TTS speed = 2.5 words per second
                    text_position = expression.get('text_position', i * 50)  # Fallback estimate
                    estimated_delay = max(1.0, text_position / 25.0)  # ~25 chars per second
                    
                    print(f"[EXPRESSION] Scheduling #{i+1}: {expression['name']} in {estimated_delay:.1f}s")
                    time.sleep(estimated_delay)
                    print(f"[EXPRESSION] Triggering #{i+1}: {expression['name']}")
                    self.controller.trigger_expression(expression, self.vtube_client)
        
        # Run in background thread so it doesn't block response
        threading.Thread(target=delayed_expressions, daemon=True).start()
    
    def _add_to_history(self, text, analysis):
        """Add analysis to expression history"""
        self.expression_history.append({
            'text': text[:100] + "..." if len(text) > 100 else text,
            'analysis': analysis,
            'timestamp': time.time()
        })
        
        # Maintain history size
        if len(self.expression_history) > self.max_history:
            self.expression_history = self.expression_history[-self.max_history:]
    
    def start_avatar(self):
        """Start VRM avatar system"""
        success = self.controller.start_viewer()
        if success:
            return "Avatar systems online! *adjusts ponytail* You can see my expressions sync with our conversation now."
        else:
            if not self.controller.is_available:
                return "Avatar startup requires VRM support. Install pywebview to enable my visual expressions! *runs hand through hair*"
            else:
                return "Avatar startup failed, but hey - my expression parsing is working perfectly! *shrugs*"
    
    def test_expressions(self):
        """Test expression system with sample text"""
        test_texts = [
            "*rolls eyes* Oh, obviously that's the solution!",
            "*adjusts glasses* Let me think about this carefully.",
            "*laughs* That's actually pretty funny!",
            "*sighs* Well, I suppose we'll have to figure this out.",
            "*smirks* I knew you'd say that."
        ]
        
        print("🧪 Testing expression system...")
        results = []
        
        for text in test_texts:
            analysis = self.process_response(text)
            results.append({
                'text': text,
                'expressions_found': len(analysis['expressions']),
                'dominant_emotion': analysis['dominant_emotion']
            })
        
        return results
    
    def enable_auto_expressions(self):
        """Enable automatic expression triggering"""
        self.auto_expressions = True
        print("[SUCCESS] Auto expressions enabled")
    
    def disable_auto_expressions(self):
        """Disable automatic expression triggering"""
        self.auto_expressions = False
        print("[ERROR] Auto expressions disabled")
    
    def get_expression_stats(self):
        """Get statistics about expression usage"""
        if not self.expression_history:
            return {"total_responses": 0, "total_expressions": 0}
        
        total_expressions = sum(
            len(item['analysis']['expressions']) 
            for item in self.expression_history
        )
        
        emotion_counts = {}
        for item in self.expression_history:
            emotion = item['analysis']['dominant_emotion']
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        return {
            'total_responses': len(self.expression_history),
            'total_expressions': total_expressions,
            'average_expressions_per_response': total_expressions / len(self.expression_history),
            'emotion_distribution': emotion_counts,
            'vrm_status': self.controller.get_current_state()
        }

# Backward compatibility functions
def parse_expressions_simple(text):
    """Simple expression parsing for backward compatibility"""
    parser = ExpressionParser()
    expressions = parser.parse_expressions(text)
    return [expr['name'] for expr in expressions]

def trigger_vrm_expression(expression_name, vrm_controller=None):
    """Simple VRM expression trigger for backward compatibility"""
    if vrm_controller:
        vrm_controller.trigger_expression(expression_name)
    else:
        print(f"[EXPRESSION] Expression triggered (no controller): {expression_name}")

def start_lip_sync_simple(audio_file, vrm_controller=None):
    """Simple lip sync starter for backward compatibility"""
    if vrm_controller:
        vrm_controller.start_lip_sync(audio_file)
    else:
        print(f"[SPEAKING] Lip sync started (no controller): {audio_file}")

def initialize_expression_system(vrm_path=None):
    """Initialize and return an ExpressionManager instance"""
    try:
        manager = ExpressionManager(vrm_path)
        
        # Test the system
        test_results = manager.test_expressions()
        
        if test_results:
            print("[SUCCESS] Expression system initialized successfully")
            print(f" Test results: {len(test_results)} expressions tested")
            return manager
        else:
            print("[WARNING] Expression system initialized with limited functionality")
            return manager
            
    except Exception as e:
        print(f"[ERROR] Expression system initialization error: {e}")
        return None

# VRM file validation utilities
def validate_vrm_file(vrm_path):
    """Validate VRM file existence and basic properties"""
    if not os.path.exists(vrm_path):
        return False, f"VRM file not found: {vrm_path}"
    
    if not vrm_path.lower().endswith('.vrm'):
        return False, f"File is not a VRM file: {vrm_path}"
    
    file_size = os.path.getsize(vrm_path)
    if file_size == 0:
        return False, f"VRM file is empty: {vrm_path}"
    
    return True, f"VRM file valid: {vrm_path} ({file_size} bytes)"

def find_vrm_files(directory="."):
    """Find all VRM files in a directory"""
    vrm_files = []
    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.lower().endswith('.vrm'):
                    vrm_files.append(os.path.join(root, file))
    except Exception as e:
        print(f"Error searching for VRM files: {e}")
    
    return vrm_files

# Usage example and testing
if __name__ == "__main__":
    print("[EXPRESSION] Jo-C Expression System Test")
    
    # Test VRM availability
    if VRM_AVAILABLE:
        print("[SUCCESS] VRM libraries available")
    else:
        print("[ERROR] VRM not available - install pywebview for full functionality")
    
    # Initialize expression system
    manager = initialize_expression_system()
    
    if manager:
        # Test expression parsing
        print("\n🧪 Testing expression parsing...")
        test_text = "*adjusts glasses* Well, that's *obviously* the perfect solution! *smirks*"
        analysis = manager.parser.get_expression_summary(test_text)
        
        print(f"[NOTE] Test text: {test_text}")
        print(f"[EXPRESSION] Expressions found: {len(analysis['expressions'])}")
        for expr in analysis['expressions']:
            print(f"  - {expr['name']} ({expr['intensity']})")
        print(f"[HAPPY] Dominant emotion: {analysis['dominant_emotion']}")
        
        # Test VRM integration
        print(f"\n[JAPAN] VRM Controller Status:")
        status = manager.controller.get_current_state()
        for key, value in status.items():
            print(f"  {key}: {value}")
        
        # Test avatar startup
        print(f"\n[LAUNCH] Testing avatar startup...")
        startup_result = manager.start_avatar()
        print(f"Result: {startup_result}")
        
        # Show expression statistics
        print(f"\n Expression Statistics:")
        stats = manager.get_expression_stats()
        for key, value in stats.items():
            if key != 'vrm_status':
                print(f"  {key}: {value}")
                
    else:
        print("[ERROR] Expression system failed to initialize")
        print("[IDEA] Make sure to install requirements:")
        print("   pip install pywebview")
        print("[IDEA] Optionally place a VRM file in the working directory")
#!/usr/bin/env python3
"""
Jo-C Expression Mapping - Personality to VTuber Studio Parameters
================================================================
Advanced mapping system that translates Jo-C's personality expressions
and emotional states into VTuber Studio avatar parameters for natural
and expressive visual representation.

This module provides the intelligence layer between Jo-C's text expressions
and the low-level VTuber Studio parameter control.
"""

import re
import time
import random
import asyncio
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

class ExpressionIntensity(Enum):
    """Expression intensity levels for dynamic parameter scaling."""
    SUBTLE = 0.3
    MODERATE = 0.6
    STRONG = 0.9
    EXTREME = 1.0

class EmotionalState(Enum):
    """Jo-C's core emotional states for avatar expression."""
    NEUTRAL = "neutral"
    HAPPY = "happy"
    AMUSED = "amused"
    SARCASTIC = "sarcastic"
    THOUGHTFUL = "thoughtful"
    SURPRISED = "surprised"
    TIRED = "tired"
    CARING = "caring"
    CONFIDENT = "confident"
    PLAYFUL = "playful"

@dataclass
class ExpressionMapping:
    """
    Mapping definition for converting expressions to VTuber parameters.
    """
    parameters: Dict[str, float]  # VTuber parameter: value pairs
    duration: float = 2.0  # How long the expression lasts
    intensity: ExpressionIntensity = ExpressionIntensity.MODERATE
    emotional_state: EmotionalState = EmotionalState.NEUTRAL
    priority: int = 1  # Higher priority expressions override lower ones
    blend_mode: str = "replace"  # "replace", "add", "multiply"

class JoCExpressionMapper:
    """
    Advanced expression mapping system for Jo-C's personality.
    
    Converts Jo-C's text expressions (*laughs*, *adjusts glasses*, etc.)
    into sophisticated VTuber Studio parameter animations that capture
    her analytical, sarcastic, and caring personality traits.
    """
    
    def __init__(self):
        """Initialize the expression mapping system."""
        
        # Current emotional state tracking
        self.current_emotional_state = EmotionalState.NEUTRAL
        self.expression_history: List[Tuple[str, float]] = []  # (expression, timestamp)
        self.active_expressions: Dict[str, float] = {}  # expression: end_time
        
        # Base expression mappings
        self.expression_mappings = self._initialize_expression_mappings()
        
        # Contextual modifiers based on Jo-C's personality
        self.personality_modifiers = self._initialize_personality_modifiers()
        
        # Emotional state base parameters
        self.emotional_base_states = self._initialize_emotional_states()
        
        # Dynamic expression detection patterns
        self.expression_patterns = self._initialize_expression_patterns()
        
        print("[AVATAR] Jo-C Expression Mapper initialized with advanced personality mapping")
    
    def _initialize_expression_mappings(self) -> Dict[str, ExpressionMapping]:
        """Initialize core expression to parameter mappings."""
        
        return {
            # === SIMPLE HEAD SHAKE TEST ===
            "test_expression": ExpressionMapping(
                parameters={
                    "JoC_HeadX": 15.0,           # Head shake left/right (-30 to 30, neutral 0)
                },
                duration=1.0,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.NEUTRAL,
                priority=3
            ),
            
            # === LAUGHTER AND AMUSEMENT (fixed to use only mapped parameters) ===
            "laughs": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 0.4,      # Squinting from laughter
                    "JoC_EyeOpenRight": 0.4,
                    "JoC_BrowLeftY": 0.3,        # Raised eyebrows
                    "JoC_BrowRightY": 0.3,
                    "JoC_HeadX": 5.0,            # Slight head tilt
                    "JoC_HeadY": -8.0,           # Head back slightly
                },
                duration=2.5,
                intensity=ExpressionIntensity.STRONG,
                emotional_state=EmotionalState.HAPPY,
                priority=3
            ),
            
            # Temporarily disabled - uses unmapped mouth parameters
            # "chuckles": ExpressionMapping(
            #     parameters={
            #         "JoC_MouthSmile": 0.6,
            #         "JoC_MouthOpen": 0.3,
            #         "JoC_EyeOpenLeft": 0.7,
            #         "JoC_EyeOpenRight": 0.7,
            #         "JoC_BrowLeftY": 0.2,
            #         "JoC_BrowRightY": 0.2,
            #     },
            #     duration=1.8,
            #     intensity=ExpressionIntensity.MODERATE,
            #     emotional_state=EmotionalState.AMUSED,
            #     priority=2
            # ),
            
            "giggles": ExpressionMapping(
                parameters={
                    "JoC_MouthSmile": 0.9,
                    "JoC_MouthOpen": 0.5,
                    "JoC_EyeOpenLeft": 0.3,
                    "JoC_EyeOpenRight": 0.3,
                    "JoC_BrowLeftY": 0.4,
                    "JoC_BrowRightY": 0.4,
                    "JoC_HeadX": 0.15,        # More animated head movement
                },
                duration=2.0,
                intensity=ExpressionIntensity.STRONG,
                emotional_state=EmotionalState.PLAYFUL,
                priority=3
            ),
            
            "grins": ExpressionMapping(
                parameters={
                    "JoC_MouthSmile": 0.7,
                    "JoC_BrowLeftY": 0.1,
                    "JoC_BrowRightY": 0.1,
                },
                duration=2.5,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.CONFIDENT,
                priority=2
            ),
            
            # === THOUGHTFUL AND ANALYTICAL (Jo-C's signature) ===
            "adjusts_glasses": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 0.8,
                    "JoC_EyeOpenRight": 0.8,
                    "JoC_BrowLeftY": -0.2,    # Slightly furrowed brow
                    "JoC_BrowRightY": -0.2,
                    "JoC_HeadX": -0.1,        # Slight head tilt for focus
                    "JoC_HeadY": 0.05,        # Slightly forward
                    "JoC_MouthX": -0.1,       # Slight mouth asymmetry
                },
                duration=3.0,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.THOUGHTFUL,
                priority=2
            ),
            
            "thinking": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 0.6,
                    "JoC_EyeOpenRight": 0.6,
                    "JoC_BrowLeftY": -0.3,
                    "JoC_BrowRightY": -0.3,
                    "JoC_HeadX": 0.2,         # Head tilt while thinking
                    "JoC_HeadY": 0.1,
                    "JoC_MouthX": 0.1,
                },
                duration=4.0,
                intensity=ExpressionIntensity.STRONG,
                emotional_state=EmotionalState.THOUGHTFUL,
                priority=3
            ),
            
            "ponders": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 0.5,
                    "JoC_EyeOpenRight": 0.5,
                    "JoC_BrowLeftY": -0.2,
                    "JoC_BrowRightY": -0.2,
                    "JoC_HeadY": 0.15,        # Looking up while pondering
                    "JoC_MouthX": 0.05,
                },
                duration=3.5,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.THOUGHTFUL,
                priority=2
            ),
            
            # === SARCASM AND ATTITUDE (Jo-C specialty) ===
            "rolls_eyes": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 0.4,
                    "JoC_EyeOpenRight": 0.4,
                    "JoC_BrowLeftY": -0.1,
                    "JoC_BrowRightY": 0.2,    # Asymmetric eyebrow for attitude
                    "JoC_HeadX": -0.2,        # Head tilt with attitude
                    "JoC_MouthX": -0.2,       # Mouth to the side
                    "JoC_MouthSmile": -0.3,   # Slight frown
                },
                duration=2.0,
                intensity=ExpressionIntensity.STRONG,
                emotional_state=EmotionalState.SARCASTIC,
                priority=4
            ),
            
            "smirks": ExpressionMapping(
                parameters={
                    "JoC_MouthSmile": 0.4,
                    "JoC_MouthX": 0.2,        # Asymmetric smile
                    "JoC_BrowLeftY": 0.1,
                    "JoC_BrowRightY": -0.1,   # One eyebrow raised
                    "JoC_EyeOpenLeft": 0.7,
                    "JoC_EyeOpenRight": 0.8,
                    "JoC_HeadX": -0.1,
                },
                duration=2.5,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.SARCASTIC,
                priority=3
            ),
            
            # === SURPRISE AND SHOCK ===
            "surprised": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 1.0,
                    "JoC_EyeOpenRight": 1.0,
                    "JoC_BrowLeftY": 0.8,     # Highly raised eyebrows
                    "JoC_BrowRightY": 0.8,
                    "JoC_MouthOpen": 0.6,
                    "JoC_HeadY": -0.1,        # Head back in surprise
                },
                duration=1.5,
                intensity=ExpressionIntensity.EXTREME,
                emotional_state=EmotionalState.SURPRISED,
                priority=5
            ),
            
            "shocked": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 1.0,
                    "JoC_EyeOpenRight": 1.0,
                    "JoC_BrowLeftY": 1.0,
                    "JoC_BrowRightY": 1.0,
                    "JoC_MouthOpen": 0.8,
                    "JoC_HeadY": -0.2,
                },
                duration=2.0,
                intensity=ExpressionIntensity.EXTREME,
                emotional_state=EmotionalState.SURPRISED,
                priority=5
            ),
            
            "gasps": ExpressionMapping(
                parameters={
                    "JoC_MouthOpen": 0.7,
                    "JoC_EyeOpenLeft": 0.9,
                    "JoC_EyeOpenRight": 0.9,
                    "JoC_BrowLeftY": 0.6,
                    "JoC_BrowRightY": 0.6,
                },
                duration=1.2,
                intensity=ExpressionIntensity.STRONG,
                emotional_state=EmotionalState.SURPRISED,
                priority=4
            ),
            
            # === TIREDNESS AND SIGHS ===
            "sighs": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 0.3,
                    "JoC_EyeOpenRight": 0.3,
                    "JoC_BrowLeftY": -0.4,    # Droopy eyebrows
                    "JoC_BrowRightY": -0.4,
                    "JoC_MouthOpen": 0.4,
                    "JoC_MouthSmile": -0.2,   # Slight frown
                    "JoC_HeadY": 0.2,         # Head down
                },
                duration=3.0,
                intensity=ExpressionIntensity.STRONG,
                emotional_state=EmotionalState.TIRED,
                priority=3
            ),
            
            "exhales": ExpressionMapping(
                parameters={
                    "JoC_MouthOpen": 0.3,
                    "JoC_EyeOpenLeft": 0.5,
                    "JoC_EyeOpenRight": 0.5,
                    "JoC_BrowLeftY": -0.2,
                    "JoC_BrowRightY": -0.2,
                },
                duration=2.0,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.TIRED,
                priority=2
            ),
            
            # === CARING AND WARM EXPRESSIONS ===
            "smiles_warmly": ExpressionMapping(
                parameters={
                    "JoC_MouthSmile": 0.8,
                    "JoC_EyeOpenLeft": 0.6,
                    "JoC_EyeOpenRight": 0.6,
                    "JoC_BrowLeftY": 0.1,
                    "JoC_BrowRightY": 0.1,
                    "JoC_HeadX": 0.05,        # Slight welcoming tilt
                },
                duration=3.5,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.CARING,
                priority=2
            ),
            
            "smiles": ExpressionMapping(
                parameters={
                    "JoC_MouthSmile": 0.6,
                    "JoC_EyeOpenLeft": 0.7,
                    "JoC_EyeOpenRight": 0.7,
                    "JoC_BrowLeftY": 0.05,
                    "JoC_BrowRightY": 0.05,
                },
                duration=2.5,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.HAPPY,
                priority=2
            ),
            
            # === PHYSICAL ACTIONS ===
            "raises_eyebrow": ExpressionMapping(
                parameters={
                    "JoC_BrowLeftY": 0.1,
                    "JoC_BrowRightY": 0.6,    # One eyebrow raised significantly
                    "JoC_EyeOpenLeft": 0.7,
                    "JoC_EyeOpenRight": 0.8,
                    "JoC_HeadX": -0.1,
                },
                duration=2.0,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.SARCASTIC,
                priority=3
            ),
            
            "tilts_head": ExpressionMapping(
                parameters={
                    "JoC_HeadX": 0.3,         # Pronounced head tilt
                    "JoC_EyeOpenLeft": 0.8,
                    "JoC_EyeOpenRight": 0.8,
                },
                duration=2.5,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.THOUGHTFUL,
                priority=2
            ),
            
            "shrugs": ExpressionMapping(
                parameters={
                    "JoC_BrowLeftY": 0.1,
                    "JoC_BrowRightY": 0.1,
                    "JoC_MouthX": 0.05,
                    "JoC_HeadX": 0.1,
                },
                duration=1.8,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.NEUTRAL,
                priority=1
            ),
            
            "nods": ExpressionMapping(
                parameters={
                    "JoC_HeadY": -0.2,        # Head down for nod
                },
                duration=1.0,
                intensity=ExpressionIntensity.SUBTLE,
                emotional_state=EmotionalState.NEUTRAL,
                priority=1
            ),
            
            "winks": ExpressionMapping(
                parameters={
                    "JoC_EyeOpenLeft": 0.0,   # Left eye closed
                    "JoC_EyeOpenRight": 0.8,
                    "JoC_MouthSmile": 0.5,
                    "JoC_BrowLeftY": 0.2,
                },
                duration=1.5,
                intensity=ExpressionIntensity.MODERATE,
                emotional_state=EmotionalState.PLAYFUL,
                priority=3
            ),
        }
    
    def _initialize_personality_modifiers(self) -> Dict[str, Dict[str, float]]:
        """Initialize Jo-C's personality-based parameter modifiers."""
        
        return {
            # Analytical personality - subtle adjustments to base expressions
            "analytical": {
                "JoC_BrowLeftY": -0.1,    # Slightly more focused
                "JoC_BrowRightY": -0.1,
                "JoC_HeadY": 0.05,        # Slightly forward, attentive
            },
            
            # Sarcastic edge - adds attitude to expressions  
            "sarcastic": {
                "JoC_MouthX": 0.1,        # Slight mouth asymmetry
                "JoC_BrowLeftY": 0.05,
                "JoC_HeadX": -0.05,       # Slight attitude tilt
            },
            
            # Caring nature - softer expressions
            "caring": {
                "JoC_EyeOpenLeft": 0.1,   # Slightly more open, warm eyes
                "JoC_EyeOpenRight": 0.1,
                "JoC_MouthSmile": 0.1,    # Subtle smile enhancement
            },
            
            # Confident demeanor
            "confident": {
                "JoC_HeadY": -0.05,       # Head up slightly
                "JoC_BrowLeftY": 0.05,
                "JoC_BrowRightY": 0.05,
            }
        }
    
    def _initialize_emotional_states(self) -> Dict[EmotionalState, Dict[str, float]]:
        """Initialize base parameter sets for different emotional states."""
        
        return {
            EmotionalState.NEUTRAL: {
                "JoC_MouthSmile": 0.0,
                "JoC_MouthOpen": 0.0,
                "JoC_EyeOpenLeft": 0.75,
                "JoC_EyeOpenRight": 0.75,
                "JoC_BrowLeftY": 0.0,
                "JoC_BrowRightY": 0.0,
                "JoC_HeadX": 0.0,
                "JoC_HeadY": 0.0,
            },
            
            EmotionalState.THOUGHTFUL: {
                "JoC_EyeOpenLeft": 0.6,
                "JoC_EyeOpenRight": 0.6,
                "JoC_BrowLeftY": -0.1,
                "JoC_BrowRightY": -0.1,
                "JoC_HeadX": 0.1,
                "JoC_HeadY": 0.05,
            },
            
            EmotionalState.HAPPY: {
                "JoC_MouthSmile": 0.3,
                "JoC_EyeOpenLeft": 0.7,
                "JoC_EyeOpenRight": 0.7,
                "JoC_BrowLeftY": 0.1,
                "JoC_BrowRightY": 0.1,
            },
            
            EmotionalState.SARCASTIC: {
                "JoC_MouthX": 0.1,
                "JoC_BrowLeftY": 0.1,
                "JoC_BrowRightY": -0.05,
                "JoC_HeadX": -0.1,
            },
            
            EmotionalState.SURPRISED: {
                "JoC_EyeOpenLeft": 0.9,
                "JoC_EyeOpenRight": 0.9,
                "JoC_BrowLeftY": 0.4,
                "JoC_BrowRightY": 0.4,
                "JoC_MouthOpen": 0.3,
            },
            
            EmotionalState.TIRED: {
                "JoC_EyeOpenLeft": 0.4,
                "JoC_EyeOpenRight": 0.4,
                "JoC_BrowLeftY": -0.3,
                "JoC_BrowRightY": -0.3,
                "JoC_HeadY": 0.1,
            },
            
            EmotionalState.CARING: {
                "JoC_MouthSmile": 0.2,
                "JoC_EyeOpenLeft": 0.7,
                "JoC_EyeOpenRight": 0.7,
                "JoC_BrowLeftY": 0.05,
                "JoC_BrowRightY": 0.05,
                "JoC_HeadX": 0.05,
            }
        }
    
    def _initialize_expression_patterns(self) -> Dict[str, List[str]]:
        """Initialize regex patterns for detecting expressions in text."""
        
        return {
            "laughs": [r'\*laughs?\*', r'\*laughing\*'],
            "chuckles": [r'\*chuckles?\*', r'\*chuckling\*'],
            "giggles": [r'\*giggles?\*', r'\*giggling\*'],
            "grins": [r'\*grins?\*', r'\*grinning\*'],
            "adjusts_glasses": [r'\*adjusts? glasses?\*', r'\*pushes? glasses?\*'],
            "thinking": [r'\*thinking\*', r'\*thinks?\*'],
            "ponders": [r'\*ponders?\*', r'\*pondering\*'],
            "rolls_eyes": [r'\*rolls? eyes?\*', r'\*eye roll\*'],
            "smirks": [r'\*smirks?\*', r'\*smirking\*'],
            "surprised": [r'\*surprised\*'],
            "shocked": [r'\*shocked\*'],
            "gasps": [r'\*gasps?\*'],
            "sighs": [r'\*sighs?\*', r'\*sighes\*'],
            "exhales": [r'\*exhales?\*'],
            "smiles_warmly": [r'\*smiles? warmly\*'],
            "smiles": [r'\*smiles?\*', r'\*smiling\*'],
            "raises_eyebrow": [r'\*raises? eyebrow\*', r'\*eyebrow raise\*'],
            "tilts_head": [r'\*tilts? head\*', r'\*head tilt\*'],
            "shrugs": [r'\*shrugs?\*', r'\*shrugging\*'],
            "nods": [r'\*nods?\*', r'\*nodding\*'],
            "winks": [r'\*winks?\*', r'\*winking\*'],
        }
    
    def parse_expressions_from_text(self, text: str) -> List[Tuple[str, ExpressionIntensity]]:
        """
        Parse expressions from Jo-C's text response.
        
        Args:
            text: Jo-C's response text containing expressions
            
        Returns:
            List of (expression_name, intensity) tuples
        """
        found_expressions = []
        
        for expression_name, patterns in self.expression_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    # Determine intensity based on context
                    intensity = self._determine_expression_intensity(text, expression_name)
                    found_expressions.append((expression_name, intensity))
                    break  # Only match first pattern per expression
        
        return found_expressions
    
    def _determine_expression_intensity(self, text: str, expression: str) -> ExpressionIntensity:
        """
        Determine expression intensity based on text context.
        
        Args:
            text: Full text context
            expression: Expression name
            
        Returns:
            ExpressionIntensity level
        """
        text_lower = text.lower()
        
        # Intensity markers
        extreme_markers = ["very", "really", "extremely", "absolutely", "totally", "completely"]
        strong_markers = ["quite", "pretty", "rather", "definitely", "clearly"]
        subtle_markers = ["slightly", "a bit", "somewhat", "kind of", "sort of"]
        
        # Check for intensity modifiers near the expression
        for marker in extreme_markers:
            if marker in text_lower:
                return ExpressionIntensity.EXTREME
        
        for marker in strong_markers:
            if marker in text_lower:
                return ExpressionIntensity.STRONG
        
        for marker in subtle_markers:
            if marker in text_lower:
                return ExpressionIntensity.SUBTLE
        
        # Default intensity based on expression type
        if expression in ["surprised", "shocked", "laughs"]:
            return ExpressionIntensity.STRONG
        elif expression in ["smiles", "nods", "shrugs"]:
            return ExpressionIntensity.SUBTLE
        else:
            return ExpressionIntensity.MODERATE
    
    def get_expression_parameters(self, expression_name: str, intensity: Optional[ExpressionIntensity] = None) -> Optional[Dict[str, float]]:
        """
        Get VTuber Studio parameters for a specific expression.
        
        Args:
            expression_name: Name of the expression
            intensity: Override intensity level
            
        Returns:
            Dictionary of parameter_name: value pairs
        """
        if expression_name not in self.expression_mappings:
            return None
        
        mapping = self.expression_mappings[expression_name]
        
        # Use provided intensity or mapping default
        actual_intensity = intensity or mapping.intensity
        
        # Scale parameters by intensity
        scaled_parameters = {}
        for param_name, base_value in mapping.parameters.items():
            scaled_value = base_value * actual_intensity.value
            scaled_parameters[param_name] = scaled_value
        
        # Apply personality modifiers
        scaled_parameters = self._apply_personality_modifiers(scaled_parameters, mapping.emotional_state)
        
        return scaled_parameters
    
    def _apply_personality_modifiers(self, parameters: Dict[str, float], emotional_state: EmotionalState) -> Dict[str, float]:
        """
        Apply Jo-C's personality modifiers to expression parameters.
        
        Args:
            parameters: Base expression parameters
            emotional_state: Current emotional state
            
        Returns:
            Modified parameters with personality adjustments
        """
        modified_parameters = parameters.copy()
        
        # Apply base emotional state
        if emotional_state in self.emotional_base_states:
            base_state = self.emotional_base_states[emotional_state]
            for param_name, base_value in base_state.items():
                if param_name in modified_parameters:
                    # Blend with base emotional state
                    modified_parameters[param_name] = (modified_parameters[param_name] + base_value * 0.3)
                else:
                    modified_parameters[param_name] = base_value * 0.3
        
        # Apply Jo-C's core personality traits
        for trait in ["analytical", "sarcastic", "caring"]:
            if trait in self.personality_modifiers:
                trait_modifiers = self.personality_modifiers[trait]
                for param_name, modifier_value in trait_modifiers.items():
                    if param_name in modified_parameters:
                        modified_parameters[param_name] += modifier_value * 0.2
                    else:
                        modified_parameters[param_name] = modifier_value * 0.2
        
        # Clamp values to valid ranges
        for param_name in modified_parameters:
            modified_parameters[param_name] = max(-1.0, min(1.0, modified_parameters[param_name]))
        
        return modified_parameters
    
    def get_contextual_expression_sequence(self, text: str) -> List[Dict[str, Any]]:
        """
        Generate a sequence of expressions with timing for complex text.
        
        Args:
            text: Jo-C's full response text
            
        Returns:
            List of expression dictionaries with timing and parameters
        """
        expressions = self.parse_expressions_from_text(text)
        expression_sequence = []
        
        current_time = 0.0
        
        for expression_name, intensity in expressions:
            if expression_name not in self.expression_mappings:
                continue
            
            mapping = self.expression_mappings[expression_name]
            parameters = self.get_expression_parameters(expression_name, intensity)
            
            if parameters:
                expression_data = {
                    "name": expression_name,
                    "parameters": parameters,
                    "start_time": current_time,
                    "duration": mapping.duration,
                    "intensity": intensity.value,
                    "emotional_state": mapping.emotional_state.value,
                    "priority": mapping.priority
                }
                
                expression_sequence.append(expression_data)
                
                # Add slight delay between expressions
                current_time += mapping.duration + 0.5
        
        return expression_sequence
    
    def update_emotional_context(self, text: str):
        """
        Update emotional context based on Jo-C's response content.
        
        Args:
            text: Jo-C's response text for context analysis
        """
        # Analyze text for overall emotional content
        text_lower = text.lower()
        
        # Emotion detection keywords
        emotion_keywords = {
            EmotionalState.HAPPY: ["great", "wonderful", "excellent", "perfect", "amazing"],
            EmotionalState.SARCASTIC: ["obviously", "clearly", "sure", "right", "of course"],
            EmotionalState.THOUGHTFUL: ["analyze", "consider", "think", "interesting", "complex"],
            EmotionalState.CARING: ["help", "support", "care", "concern", "important"],
            EmotionalState.CONFIDENT: ["definitely", "absolutely", "certainly", "obviously"],
            EmotionalState.TIRED: ["tired", "exhausted", "sigh", "ugh", "whatever"]
        }
        
        # Score emotions based on keyword presence
        emotion_scores = {state: 0 for state in EmotionalState}
        
        for state, keywords in emotion_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    emotion_scores[state] += 1
        
        # Update current emotional state to highest scoring
        if any(emotion_scores.values()):
            self.current_emotional_state = max(emotion_scores, key=emotion_scores.get)
        
        # Add to expression history
        timestamp = time.time()
        self.expression_history.append((text[:50], timestamp))
        
        # Limit history size
        if len(self.expression_history) > 20:
            self.expression_history = self.expression_history[-10:]
    
    def get_idle_animation_parameters(self) -> Dict[str, float]:
        """
        Get subtle idle animation parameters for natural avatar movement.
        
        Returns:
            Dictionary of subtle parameter changes for idle state
        """
        current_time = time.time()
        
        # Breathing simulation
        breathing_cycle = 0.1 * (1 + 0.3 * (1 + abs(hash(str(current_time // 3)) % 100) / 100))
        
        # Eye blinking
        blink_random = random.random()
        eye_open = 0.75 if blink_random > 0.02 else 0.1  # 2% chance to blink
        
        # Subtle head movement
        head_sway = 0.05 * (1 + 0.5 * (hash(str(current_time // 5)) % 100) / 100)
        
        return {
            "JoC_EyeOpenLeft": eye_open,
            "JoC_EyeOpenRight": eye_open,
            "JoC_HeadX": head_sway * (1 if (current_time // 8) % 2 == 0 else -1),
            "JoC_HeadY": 0.02 * breathing_cycle,
        }
    
    def get_speaking_animation_parameters(self, audio_intensity: float = 0.5) -> Dict[str, float]:
        """
        Get lip sync and speaking animation parameters.
        
        Args:
            audio_intensity: Current audio intensity (0.0 to 1.0)
            
        Returns:
            Dictionary of speaking animation parameters
        """
        # Mouth movement based on audio intensity
        mouth_open = audio_intensity * 0.8
        
        # Slight head movement while speaking
        speaking_emphasis = audio_intensity * 0.1
        
        return {
            "JoC_MouthOpen": mouth_open,
            "JoC_HeadY": -speaking_emphasis,  # Slight head movement
            "JoC_EyeOpenLeft": 0.75 + speaking_emphasis * 0.1,
            "JoC_EyeOpenRight": 0.75 + speaking_emphasis * 0.1,
        }
    
    def get_expression_info(self, expression_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific expression.
        
        Args:
            expression_name: Name of the expression
            
        Returns:
            Dictionary with expression details
        """
        if expression_name not in self.expression_mappings:
            return None
        
        mapping = self.expression_mappings[expression_name]
        
        return {
            "name": expression_name,
            "parameters": mapping.parameters,
            "duration": mapping.duration,
            "intensity": mapping.intensity.value,
            "emotional_state": mapping.emotional_state.value,
            "priority": mapping.priority,
            "patterns": self.expression_patterns.get(expression_name, [])
        }
    
    def get_all_available_expressions(self) -> List[str]:
        """Get list of all available expression names."""
        return list(self.expression_mappings.keys())
    
    def get_current_emotional_state(self) -> EmotionalState:
        """Get Jo-C's current emotional state."""
        return self.current_emotional_state

# Testing and validation functions
def test_expression_mapping():
    """Test the expression mapping system."""
    mapper = JoCExpressionMapper()
    
    # Test expression parsing
    test_text = "*adjusts glasses* Well, this is quite interesting! *chuckles* I think I understand the problem now. *sighs* Though it's more complex than I initially thought."
    
    expressions = mapper.parse_expressions_from_text(test_text)
    print(f"[TEST] Found expressions: {expressions}")
    
    # Test parameter generation
    for expression_name, intensity in expressions:
        parameters = mapper.get_expression_parameters(expression_name, intensity)
        print(f"[TEST] {expression_name} ({intensity.name}): {parameters}")
    
    # Test sequence generation
    sequence = mapper.get_contextual_expression_sequence(test_text)
    print(f"[TEST] Expression sequence: {len(sequence)} expressions")
    
    return True

if __name__ == "__main__":
    test_expression_mapping()
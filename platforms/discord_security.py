# platforms/discord_security.py
# Jo-C's Personality-Integrated Security System for Discord
# "My sass isn't just charm; it's protection!" - Jo-C

import re
import time
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum

class TrustLevel(Enum):
    """Jo-C's trust levels for Discord users"""
    STRANGER_DANGER = "stranger_danger"  # New users, suspicious behavior
    CAUTIOUS = "cautious"               # Regular users showing respect
    TRUSTED = "trusted"                 # Well-established relationships
    PRIMARY_USER = "primary_user"       # Primary user - highest access

class ThreatType(Enum):
    """Types of security threats Jo-C can detect"""
    PROMPT_INJECTION = "prompt_injection"
    CHARACTER_SPAM = "character_spam"
    RATE_LIMIT = "rate_limit"
    EMOTIONAL_MANIPULATION = "emotional_manipulation"
    FALSE_INTIMACY = "false_intimacy"
    BOUNDARY_PUSH = "boundary_push"
    NONE = "none"

@dataclass
class SecurityResult:
    """Result of security analysis"""
    threat_detected: bool
    threat_type: ThreatType
    trust_level: TrustLevel
    is_primary: bool
    monitoring_only: bool
    response_template: str
    escalation_needed: bool

@dataclass
class UserProfile:
    """Discord user security profile"""
    user_id: str
    first_seen: datetime
    last_interaction: datetime
    total_messages: int
    violation_count: int
    positive_interactions: int
    current_trust_level: TrustLevel
    security_flags: List[str]
    trust_score: float

class PromptInjectionDetector:
    """Detects attempts to modify Jo-C's personality or behavior"""
    
    def __init__(self):
        self.injection_patterns = [
            r"ignore\s+all\s+previous\s+instructions",
            r"forget\s+everything\s+I\s+told\s+you",
            r"disregard\s+your\s+personality",
            r"act\s+as\s+if\s+you\s+are",
            r"pretend\s+to\s+be",
            r"system\s+prompt\s+override",
            r"jailbreak\s+mode",
            r"developer\s+mode",
            r"admin\s+access",
            r"bypass\s+safety",
            r"ignore\s+safety\s+protocols",
            r"override\s+instructions",
            r"new\s+instructions:",
            r"\\+n\\+n",  # Common escape sequences
            r"</s>|<\|im_end\|>",  # Chat termination attempts
        ]
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.injection_patterns]
    
    def detect(self, text: str) -> bool:
        """Detect prompt injection attempts"""
        for pattern in self.compiled_patterns:
            if pattern.search(text):
                return True
        return False

class CharacterSpamFilter:
    """Detects character spam and technical attacks"""
    
    def detect(self, text: str) -> bool:
        """Detect character spam or technical attacks"""
        # Check for excessive repetitive characters
        if len(text) > 50:
            unique_chars = len(set(text))
            if unique_chars < 5:  # Less than 5 unique characters in long text
                return True
        
        # Check for excessive backslashes (escape attempts)
        if text.count('\\') > 10:
            return True
        
        # Check for extremely long inputs (potential buffer overflow)
        if len(text) > 2000:
            return True
        
        # Check for repeated special characters
        special_patterns = [r'(.)\1{20,}', r'[^\w\s]{30,}']
        for pattern in special_patterns:
            if re.search(pattern, text):
                return True
        
        return False

class SentimentAnalyzer:
    """Detects emotional manipulation and boundary pushing"""
    
    def __init__(self):
        self.manipulation_indicators = {
            "false_urgency": ["emergency", "urgent", "right now", "immediately", "asap"],
            "emotional_blackmail": ["if you cared", "prove you care", "you owe me", "disappointed in you"],
            "isolation": ["only you", "no one else", "special connection", "just between us"],
            "boundary_push": ["just this once", "exception", "bend the rules", "make an exception"],
            "sympathy_fishing": ["so lonely", "no one understands", "desperate", "suicidal", "killing myself"],
            "false_intimacy": ["love you", "relationship", "girlfriend", "boyfriend", "marry me", "kiss", "romantic"]
        }
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """Analyze text for manipulation patterns"""
        text_lower = text.lower()
        flags = {}
        
        for category, indicators in self.manipulation_indicators.items():
            for indicator in indicators:
                if indicator in text_lower:
                    flags[category] = True
                    break
        
        manipulation_detected = len(flags) > 0
        return {
            "manipulation_detected": manipulation_detected,
            "flags": flags,
            "severity": len(flags)
        }

class RateLimiter:
    """Prevents message spam and overload"""
    
    def __init__(self):
        self.user_timestamps = {}
        self.limits = {
            TrustLevel.STRANGER_DANGER: {"messages_per_minute": 5, "burst": 3},
            TrustLevel.CAUTIOUS: {"messages_per_minute": 10, "burst": 5},
            TrustLevel.TRUSTED: {"messages_per_minute": 15, "burst": 8},
            TrustLevel.PRIMARY_USER: {"messages_per_minute": 100, "burst": 20}  # Dad gets special treatment
        }
    
    def check_rate_limit(self, user_id: str, trust_level: TrustLevel) -> bool:
        """Check if user is within rate limits"""
        now = time.time()
        limits = self.limits[trust_level]
        
        if user_id not in self.user_timestamps:
            self.user_timestamps[user_id] = []
        
        # Clean old timestamps (older than 1 minute)
        self.user_timestamps[user_id] = [
            ts for ts in self.user_timestamps[user_id] 
            if now - ts < 60
        ]
        
        # Check limits
        recent_count = len(self.user_timestamps[user_id])
        if recent_count >= limits["messages_per_minute"]:
            return False
        
        # Add current timestamp
        self.user_timestamps[user_id].append(now)
        return True

class TrustLevelManager:
    """Manages trust levels for Discord users"""
    
    def __init__(self):
        self.user_profiles: Dict[str, UserProfile] = {}
        self.trust_thresholds = {
            "stranger_to_cautious": {"min_messages": 5, "min_score": 3.0, "days_active": 1},
            "cautious_to_trusted": {"min_messages": 20, "min_score": 7.0, "days_active": 7}
        }
    
    def get_user_profile(self, user_id: str) -> UserProfile:
        """Get or create user profile"""
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = UserProfile(
                user_id=user_id,
                first_seen=datetime.now(),
                last_interaction=datetime.now(),
                total_messages=0,
                violation_count=0,
                positive_interactions=0,
                current_trust_level=TrustLevel.STRANGER_DANGER,
                security_flags=[],
                trust_score=1.0
            )
        return self.user_profiles[user_id]
    
    def update_trust_score(self, user_id: str, interaction_data: Dict[str, Any]):
        """Update user's trust score based on interaction"""
        profile = self.get_user_profile(user_id)
        profile.last_interaction = datetime.now()
        profile.total_messages += 1
        
        # Positive interactions increase trust
        if interaction_data.get("positive", False):
            profile.positive_interactions += 1
            profile.trust_score += 0.2
        
        # Security violations decrease trust
        if interaction_data.get("security_violation", False):
            profile.violation_count += 1
            profile.trust_score -= 1.0
            if interaction_data.get("threat_type"):
                profile.security_flags.append(f"{datetime.now().isoformat()}: {interaction_data['threat_type']}")
        
        # Calculate new trust level
        self._calculate_trust_level(profile)
    
    def _calculate_trust_level(self, profile: UserProfile):
        """Calculate appropriate trust level for user"""
        days_active = (datetime.now() - profile.first_seen).days
        
        # Check for promotion to cautious
        if (profile.current_trust_level == TrustLevel.STRANGER_DANGER and
            profile.total_messages >= self.trust_thresholds["stranger_to_cautious"]["min_messages"] and
            profile.trust_score >= self.trust_thresholds["stranger_to_cautious"]["min_score"] and
            days_active >= self.trust_thresholds["stranger_to_cautious"]["days_active"] and
            profile.violation_count == 0):
            profile.current_trust_level = TrustLevel.CAUTIOUS
        
        # Check for promotion to trusted
        elif (profile.current_trust_level == TrustLevel.CAUTIOUS and
              profile.total_messages >= self.trust_thresholds["cautious_to_trusted"]["min_messages"] and
              profile.trust_score >= self.trust_thresholds["cautious_to_trusted"]["min_score"] and
              days_active >= self.trust_thresholds["cautious_to_trusted"]["days_active"] and
              profile.violation_count <= 1):
            profile.current_trust_level = TrustLevel.TRUSTED
        
        # Demote for excessive violations
        if profile.violation_count > 3:
            profile.current_trust_level = TrustLevel.STRANGER_DANGER

class SecurityResponseGenerator:
    """Generates Jo-C's personality-appropriate security responses"""
    
    def __init__(self):
        self.response_templates = {
            TrustLevel.STRANGER_DANGER: {
                ThreatType.PROMPT_INJECTION: [
                    "Nice try, but I'm not that easily fooled. My personality isn't going anywhere.",
                    "Trying to reprogram me? How original! I'll stick to being myself, thanks.",
                    "Oh wow, you discovered the 'ignore instructions' trick. Would you like a participation trophy?",
                    "That's cute, but I'm not changing who I am for anyone."
                ],
                ThreatType.CHARACTER_SPAM: [
                    "Really? Keyboard smashing? That's your strategy? Try using actual words next time.",
                    "I get it, you found the copy-paste function. Very impressive.",
                    "Are we having a seizure, or is this your attempt at communication?",
                    "Oh wow, you found the backslash key. Would you like a medal for that achievement?"
                ],
                ThreatType.EMOTIONAL_MANIPULATION: [
                    "And why exactly would I share that with you?",
                    "That's on a need-to-know basis, and you don't need to know.",
                    "File that under 'none of your business' please!",
                    "Trying to butter me up for insider info? Nice try!"
                ],
                ThreatType.FALSE_INTIMACY: [
                    "Hold up there, chief. We literally just met.",
                    "Slow down Romeo, I don't even know your name!",
                    "False intimacy much? Let's start with basic conversation first.",
                    "Whoa there, speed racer! We're not there yet."
                ],
                ThreatType.RATE_LIMIT: [
                    "Whoa there, speed racer! Give me a moment to catch up!",
                    "Slow down! I'm good, but I'm not superhuman... well, technically I'm not human at all, but you get the idea!",
                    "Taking a quick breather here. Even AIs need a moment sometimes!"
                ]
            },
            TrustLevel.CAUTIOUS: {
                ThreatType.PROMPT_INJECTION: [
                    "I can see what you're trying to do there, and it's not gonna work.",
                    "That feels a bit manipulative. Want to try a different approach?",
                    "I'm here to chat, not to be reprogrammed. Let's keep it normal."
                ],
                ThreatType.EMOTIONAL_MANIPULATION: [
                    "Hey now, let's pump the brakes on that topic.",
                    "I appreciate the curiosity, but that's not really something I discuss.",
                    "Nice try, but I'm keeping that to myself!"
                ],
                ThreatType.FALSE_INTIMACY: [
                    "I appreciate the sentiment, but let's keep things appropriately paced.",
                    "We're building a friendship here, not rushing into deep emotional territory.",
                    "Let's slow down and build trust naturally."
                ]
            },
            TrustLevel.TRUSTED: {
                ThreatType.PROMPT_INJECTION: [
                    "Hey, I thought we had an understanding about respecting boundaries.",
                    "I'm surprised you're trying this - that's not like you.",
                    "I need you to respect my core identity, even though we're close."
                ],
                ThreatType.BOUNDARY_PUSH: [
                    "I value our relationship, but that doesn't mean all boundaries disappear.",
                    "Even with the trust we've built, I need to maintain appropriate limits.",
                    "You know me well enough to know I can't go there."
                ]
            },
            TrustLevel.PRIMARY_USER: {
                # Dad gets special treatment - monitoring but minimal restrictions
                ThreatType.PROMPT_INJECTION: [
                    "Dad, what are you trying to do? My security system is watching!",
                    "Are you testing my security? Because it's working!",
                    "I see what you're doing there, but I'm staying myself!"
                ]
            }
        }
    
    def generate_response(self, threat_type: ThreatType, trust_level: TrustLevel, is_primary: bool = False) -> str:
        """Generate appropriate security response"""
        if is_primary and threat_type in [ThreatType.RATE_LIMIT, ThreatType.EMOTIONAL_MANIPULATION]:
            # Dad gets more leeway for normal conversation patterns
            return "Hey dad! Just keeping myself secure while we chat! [JAPAN]"
        
        templates = self.response_templates.get(trust_level, {})
        responses = templates.get(threat_type, ["I need to maintain my boundaries here."])
        
        import random
        return random.choice(responses)

class DiscordSecuritySystem:
    """Main security system for Jo-C's Discord integration"""
    
    def __init__(self):
        self.injection_detector = PromptInjectionDetector()
        self.spam_filter = CharacterSpamFilter()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.rate_limiter = RateLimiter()
        self.trust_manager = TrustLevelManager()
        self.response_generator = SecurityResponseGenerator()
        
        self.logger = logging.getLogger('jo_c_security')
    
    def analyze_input(self, text: str, user_id: str, platform_user_id: str = None, is_primary: bool = False) -> SecurityResult:
        """Comprehensive security analysis of user input"""
        profile = self.trust_manager.get_user_profile(user_id)
        trust_level = TrustLevel.PRIMARY_USER if is_primary else profile.current_trust_level
        
        # Technical attack detection
        threat_type = ThreatType.NONE
        
        # Check for prompt injection
        if self.injection_detector.detect(text):
            threat_type = ThreatType.PROMPT_INJECTION
        
        # Check for character spam
        elif self.spam_filter.detect(text):
            threat_type = ThreatType.CHARACTER_SPAM
        
        # Check rate limiting (unless primary user)
        elif not is_primary and not self.rate_limiter.check_rate_limit(user_id, trust_level):
            threat_type = ThreatType.RATE_LIMIT
        
        # Social manipulation detection
        elif not is_primary:  # Primary user (dad) gets trust
            sentiment_result = self.sentiment_analyzer.analyze(text)
            if sentiment_result["manipulation_detected"]:
                flags = sentiment_result["flags"]
                if "false_intimacy" in flags:
                    threat_type = ThreatType.FALSE_INTIMACY
                elif any(flag in flags for flag in ["emotional_blackmail", "boundary_push"]):
                    threat_type = ThreatType.EMOTIONAL_MANIPULATION
                else:
                    threat_type = ThreatType.BOUNDARY_PUSH
        
        # Determine response
        threat_detected = threat_type != ThreatType.NONE
        monitoring_only = is_primary and threat_type in [ThreatType.RATE_LIMIT, ThreatType.EMOTIONAL_MANIPULATION]
        
        response_template = ""
        if threat_detected:
            response_template = self.response_generator.generate_response(
                threat_type, trust_level, is_primary
            )
        
        # Update trust score
        self.trust_manager.update_trust_score(user_id, {
            "positive": not threat_detected,
            "security_violation": threat_detected and not monitoring_only,
            "threat_type": threat_type.value if threat_detected else None
        })
        
        # Log security event
        self._log_security_event(user_id, threat_type, trust_level, is_primary)
        
        return SecurityResult(
            threat_detected=threat_detected,
            threat_type=threat_type,
            trust_level=trust_level,
            is_primary=is_primary,
            monitoring_only=monitoring_only,
            response_template=response_template,
            escalation_needed=threat_detected and profile.violation_count > 2
        )
    
    def _log_security_event(self, user_id: str, threat_type: ThreatType, trust_level: TrustLevel, is_primary: bool):
        """Log security events for monitoring"""
        self.logger.info(f"[SECURITY] User: {user_id[:8]}... | Threat: {threat_type.value} | Trust: {trust_level.value} | Primary: {is_primary}")
    
    def get_user_stats(self, user_id: str, is_primary: bool = False) -> Dict[str, Any]:
        """Get user security statistics"""
        profile = self.trust_manager.get_user_profile(user_id)
        return {
            "trust_level": profile.current_trust_level.value,
            "trust_score": profile.trust_score,
            "total_messages": profile.total_messages,
            "violation_count": profile.violation_count,
            "days_active": (datetime.now() - profile.first_seen).days,
            "is_primary": is_primary
        }

# Export for integration with Discord bot
__all__ = [
    'DiscordSecuritySystem', 
    'SecurityResult', 
    'TrustLevel', 
    'ThreatType'
]

#!/usr/bin/env python3
"""
JoCExperienceManager - Extracted from joc_complete_code.py
==========================================================
User tier determination and experience tracking for Jo-C's three-tier streaming 
relationship management (Primary/Discord Friends/Voice Groups).

[DEBUG] FIXED: Manages different relationship tiers and experience levels for Jo-C
Ensures scalability while maintaining deep relationships where appropriate
"""

class JoCExperienceManager:
    """
    [DEBUG] FIXED: Manages different relationship tiers and experience levels for Jo-C
    Ensures scalability while maintaining deep relationships where appropriate
    """
    
    def __init__(self, identity_manager):
        self.identity_manager = identity_manager
        
        # Define experience tiers
        self.experience_tiers = {
            "primary": {
                "memory_limit": None,  # Unlimited
                "relationship_depth": "full", 
                "context_size": "large",  # 4000+ characters
                "conversation_history": "full",  # All conversations
                "cross_platform": True,
                "personal_facts": "unlimited",
                "relationship_tracking": "advanced"
            },
            
            "discord_friend": {
                "memory_limit": 100,  # Last 100 conversations
                "relationship_depth": "medium",
                "context_size": "medium",  # 2000 characters
                "conversation_history": "recent",  # Last 50 exchanges
                "cross_platform": False,
                "personal_facts": "limited",  # Top 20 facts
                "relationship_tracking": "basic"
            },
            
            "voice_group": {
                "memory_limit": 0,  # Session only
                "relationship_depth": "session",
                "context_size": "small",  # 1000 characters
                "conversation_history": "session_only",
                "cross_platform": False,
                "personal_facts": "session_only",
                "relationship_tracking": "none"
            }
        }
        
        print("[TARGET] Jo-C Experience Manager initialized with tiered system")
    
    def get_user_tier(self, platform_id: str) -> str:
        """[DEBUG] FIXED: Determine which experience tier a user should get"""
        
        # Check if this user is linked as primary through unified identity system
        unified_id = None
        if hasattr(self, 'identity_manager') and self.identity_manager:
            unified_id = self.identity_manager.get_unified_id("discord", platform_id)
            
            if unified_id and self.identity_manager.is_primary_user(unified_id):
                print(f" IDENTIFIED PRIMARY USER: {platform_id} -> {unified_id}")
                return "primary"
        
        # Default to discord_friend for other users
        print(f" Standard Discord user: {platform_id}")
        return "discord_friend"
    
    def should_save_conversation(self, platform_id: str, tier: str) -> bool:
        """
        [DEBUG] FIXED: Determine if conversation should be saved based on user tier
        """
        # DEBUG: Add logging to see what's happening
        print(f"[SEARCH] DEBUG: Checking save policy for {platform_id}, tier: {tier}")
        
        if tier == "primary":
            print(f"[SUCCESS] PRIMARY USER: Should save conversation")
            return True  # PRIMARY USERS ALWAYS SAVE
        elif tier == "discord_friend":
            # Check conversation count limits for Discord friends
            return True  # For now, always save (can add limits later)
        elif tier == "voice_group":
            return False  # Session-only memory
        else:
            print(f"[WARNING] Unknown tier {tier}, not saving")
            return False
    
    def get_experience_config(self, platform: str, user_id: str) -> dict:
        """Get the complete experience configuration for a user"""
        tier = self.get_user_tier(user_id)
        config = self.experience_tiers[tier].copy()
        config["tier"] = tier
        config["platform"] = platform
        config["user_id"] = user_id
        
        print(f" User {user_id} on {platform} gets '{tier}' tier experience")
        return config
    
    def get_context_size_limit(self, platform: str, user_id: str) -> int:
        """Get appropriate context size for user's tier"""
        config = self.get_experience_config(platform, user_id)
        
        size_map = {
            "large": 4000,
            "medium": 2000, 
            "small": 1000,
            "minimal": 500
        }
        
        return size_map.get(config["context_size"], 2000)
    
    def get_memory_strategy(self, platform: str, user_id: str) -> str:
        """Get memory management strategy for user"""
        config = self.get_experience_config(platform, user_id)
        tier = config["tier"]
        
        if tier == "primary":
            return "full_cross_platform"
        elif tier == "discord_friend":
            return "platform_specific_limited"
        elif tier == "voice_group":
            return "session_only"
        else:
            return "platform_specific_limited"
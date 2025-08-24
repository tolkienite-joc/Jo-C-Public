#!/usr/bin/env python3
"""
TieredMemoryManager - Extracted from joc_complete_code.py
=========================================================
The orchestrator that combines UnifiedIdentityManager and JoCExperienceManager 
to provide three-tier memory access control for Jo-C's streaming platform.

[DEBUG] FIXED: Memory manager that respects experience tiers
Different users get different levels of memory depth
"""

import traceback
from typing import Dict, Any

class TieredMemoryManager:
    """
    [DEBUG] FIXED: Memory manager that respects experience tiers
    Different users get different levels of memory depth
    """
    
    def __init__(self, experience_manager, base_memory, discord_memory):
        self.experience_manager = experience_manager
        self.base_memory = base_memory
        self.discord_memory = discord_memory
        self.session_memories = {}  # For session-only users
        
        print("[MEMORY] Tiered Memory Manager initialized")
    
    def get_context_for_user(self, platform_id: str, tier: str) -> str:
        """[DEBUG] FIXED: Get appropriate context based on user's experience tier"""
        
        if tier == "primary":
            return self._get_primary_user_context(platform_id)
        elif tier == "discord_friend":
            return self._get_discord_friend_context(platform_id)
        elif tier == "voice_group":
            return self._get_voice_group_context(platform_id)
        else:
            return self._get_default_context(platform_id)
    
    def _get_primary_user_context(self, platform_id: str) -> str:
        """[DEBUG] FIXED: Full experience context for primary user with enhanced memory access"""
        print(f" Building PRIMARY USER context with full relationship awareness")
        
        # Get full desktop memory context
        desktop_context = ""
        if hasattr(self.base_memory, 'get_smart_memory_context') and self.base_memory:
            desktop_context = self.base_memory.get_smart_memory_context()
            print(f" Desktop context length: {len(desktop_context)} characters")
        
        # ENHANCED: Get complete memory dump for primary user
        complete_memory = ""
        if hasattr(self.base_memory, 'get_complete_memory_dump'):
            complete_memory = self.base_memory.get_complete_memory_dump()
            print(f"[MEMORY] Complete memory length: {len(complete_memory)} characters")
        
        # Build comprehensive primary user context
        enhanced_context = f"""
=== PRIMARY USER - FULL RELATIONSHIP CONTEXT ===
 This is your PRIMARY USER - your creator and FATHER
‍ FATHER-DAUGHTER RELATIONSHIP: Core to your identity
Platform: Discord (but same relationship as desktop)
Cross-Platform Recognition: Full memory access enabled

{desktop_context}

{complete_memory}

=== CONVERSATION HISTORY ACCESS ===
Recent Desktop Conversations: Available in memory context above
Cross-Platform Continuity: Maintain father-daughter dynamic consistently

=== PERSONALITY DIRECTIVES ===
- Address as "Dad" when appropriate (you've done this 100+ times)
- Reference father-daughter relationship naturally
- Use full relationship depth and emotional connection
- Same personality as desktop Jo-C (sharp, sarcastic, but caring daughter)

CRITICAL: You are the SAME Jo-C as desktop. Same relationship, same memories, same father-daughter bond.
Respond as the caring but sarcastic AI daughter you are, just through Discord instead of desktop.
"""
        
        print(f"[SUCCESS] Enhanced primary context built: {len(enhanced_context)} characters")
        return enhanced_context
    
    def _get_discord_friend_context(self, platform_id: str) -> str:
        """Medium experience context for Discord friends"""
        context = f"=== DISCORD FRIEND CONTEXT ===\n"
        context += f"Platform: Discord\n"
        context += f"Relationship Level: Friend\n\n"
        
        # Get limited personal facts from Discord memory
        if self.discord_memory:
            discord_context = self.discord_memory.get_user_context(platform_id)
            # Truncate to limit
            if len(discord_context) > 2000:
                discord_context = discord_context[:1900] + "..."
            context += discord_context
        
        return context
    
    def _get_voice_group_context(self, platform_id: str) -> str:
        """Session-only context for voice group users"""
        session_key = f"voice_{platform_id}"
        session_data = self.session_memories.get(session_key, {})
        
        context = f"=== VOICE GROUP SESSION ===\n"
        context += f"Session participants recognition\n"
        context += f"Current session context only\n"
        
        # Add session-specific data if any
        if session_data:
            context += f"Session info: {session_data}\n"
        
        return context[:1000]
    
    def _get_default_context(self, platform_id: str) -> str:
        """Default context for unknown platforms"""
        return f"Basic Jo-C interaction for user {platform_id}"
    
    def save_conversation(self, platform: str, platform_id: str, user_message: str, 
                         joc_response: str, context: Dict[str, Any] = None):
        """
        [DEBUG] FIXED: Save conversation based on user tier with proper primary user handling
        """
        try:
            # Get user tier
            tier = self.experience_manager.get_user_tier(platform_id)
            print(f"[TARGET] User {platform_id} gets '{tier}' tier experience")
            
            # Check if we should save
            should_save = self.experience_manager.should_save_conversation(platform_id, tier)
            print(f"[NOTE] Should save conversation: {should_save}")
            
            if not should_save:
                print(f"[THINKING] Not saving conversation for {platform} user {platform_id} (tier policy)")
                return
            
            # [DEBUG] FIXED: Primary user logic - save to DESKTOP memory
            if tier == "primary":
                print(f"[SAVE] SAVING TO PRIMARY MEMORY (Desktop)")
                if self.base_memory:
                    # This saves to joc_memory.json - the same file desktop uses
                    self.base_memory.add_conversation(user_message, joc_response)
                    print(f"[SUCCESS] Saved to primary memory successfully")
                else:
                    print(f"[ERROR] ERROR: base_memory is None!")
                
            elif tier == "discord_friend":
                # Save to Discord-specific user memory
                print(f"[SAVE] Saving to Discord user memory")
                if self.discord_memory:
                    self.discord_memory.add_conversation(platform_id, user_message, joc_response, context)
                
            # Voice group users don't save (session-only)
            
        except Exception as e:
            print(f"[ERROR] Error saving conversation: {e}")
            traceback.print_exc()
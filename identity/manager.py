#!/usr/bin/env python3
"""
UnifiedIdentityManager - Extracted from joc_complete_code.py
===========================================================
Cross-platform user identity resolution for Jo-C's streaming platform.
Manages user identities across platforms (Desktop, Discord, Future Voice)
Links the same person across different interaction methods.
"""

import datetime
import os
import json
from typing import Dict, Any, Optional

class UnifiedIdentityManager:
    """
    Manages user identities across platforms (Desktop, Discord, Future Voice)
    Links the same person across different interaction methods
    """
    
    def __init__(self, identity_file="user_identities.json"):
        self.identity_file = identity_file
        self.identities = self.load_identities()
        
        # Platform prefixes for memory systems
        self.platform_prefixes = {
            "desktop": "desktop_primary",
            "discord": "discord_user_",
            "voice": "voice_user_",  # Future voice calls
            "web": "web_user_"       # Future web interface
        }
        
        print(" Unified Identity Manager initialized")
    
    def load_identities(self) -> Dict[str, Any]:
        """Load user identity mappings"""
        if os.path.exists(self.identity_file):
            try:
                with open(self.identity_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, UnicodeDecodeError):
                print("[WARNING] Identity file corrupted, creating fresh")
                return self.create_fresh_identities()
        else:
            return self.create_fresh_identities()
    
    def create_fresh_identities(self) -> Dict[str, Any]:
        """Create fresh identity mapping structure"""
        return {
            "users": {},  # unified_user_id -> user_info
            "platform_mappings": {
                "desktop": {},      # "primary" -> unified_user_id
                "discord": {},      # "discord_123456" -> unified_user_id  
                "voice": {},        # "voice_speaker_1" -> unified_user_id
                "web": {}           # "web_session_abc" -> unified_user_id
            },
            "memory_mappings": {},  # unified_user_id -> list of memory_file_paths
            "version": "2.0"
        }
    
    def save_identities(self):
        """Save identity mappings"""
        try:
            with open(self.identity_file, 'w', encoding='utf-8') as f:
                json.dump(self.identities, f, indent=2, ensure_ascii=False)
            print("[SAVE] Identity mappings saved")
        except Exception as e:
            print(f"[ERROR] Failed to save identities: {e}")
    
    def create_unified_user(self, primary_name: str, platform: str, platform_id: str) -> str:
        """Create a new unified user identity"""
        # Generate unified user ID
        unified_id = f"user_{len(self.identities['users']) + 1:03d}_{primary_name.lower().replace(' ', '_')}"
        
        # Create user record
        self.identities["users"][unified_id] = {
            "primary_name": primary_name,
            "created": datetime.datetime.now().isoformat(),
            "platforms": {platform: platform_id},
            "memory_files": [],
            "relationship_level": "new",
            "preferences": {}
        }
        
        # Add platform mapping
        self.identities["platform_mappings"][platform][platform_id] = unified_id
        
        self.save_identities()
        print(f" Created unified user: {unified_id} for {primary_name}")
        
        return unified_id
    
    def link_platform_identity(self, unified_id: str, platform: str, platform_id: str):
        """Link an existing unified user to a new platform"""
        if unified_id not in self.identities["users"]:
            print(f"[ERROR] Unified user {unified_id} not found")
            return False
        
        # Add platform to user record
        self.identities["users"][unified_id]["platforms"][platform] = platform_id
        
        # Add platform mapping
        self.identities["platform_mappings"][platform][platform_id] = unified_id
        
        self.save_identities()
        print(f" Linked {platform}:{platform_id} to unified user {unified_id}")
        
        return True
    
    def get_unified_id(self, platform: str, platform_id: str) -> Optional[str]:
        """Get unified user ID from platform-specific ID"""
        return self.identities["platform_mappings"].get(platform, {}).get(platform_id)
    
    def get_user_info(self, unified_id: str) -> Optional[Dict[str, Any]]:
        """Get unified user information"""
        return self.identities["users"].get(unified_id)
    
    def is_primary_user(self, unified_id: str) -> bool:
        """Check if this is the primary desktop user (you!)"""
        user_info = self.get_user_info(unified_id)
        if not user_info:
            return False
        
        # Primary user is the first user created OR has desktop platform
        return "desktop" in user_info.get("platforms", {})
    
    def setup_primary_user_link(self, discord_user_id: str, discord_username: str):
        """Set up the primary desktop user's Discord link"""
        # Check if primary user already exists
        primary_unified_id = self.get_unified_id("desktop", "primary")
        
        if not primary_unified_id:
            # Create primary user identity
            primary_unified_id = self.create_unified_user("Primary User", "desktop", "primary")
        
        # Link Discord identity to primary user
        self.link_platform_identity(primary_unified_id, "discord", discord_user_id)
        
        # Update user info with Discord details
        user_info = self.identities["users"][primary_unified_id]
        user_info["discord_username"] = discord_username
        user_info["last_discord_link"] = datetime.datetime.now().isoformat()
        
        self.save_identities()
        print(f" Primary user linked to Discord: {discord_username}")
        
        return primary_unified_id
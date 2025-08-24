#!/usr/bin/env python3
"""
Discord Bot Module - Extracted from joc_complete_code.py
=======================================================
Complete EnhancedDiscordBot class with real Discord functionality, cross-platform memory 
integration, enhanced formatting, and voice channel preparation for Jo-C's streaming platform.
This system provides full Discord integration with unified memory and three-tier experience management.
"""

import os
import re
import json
import datetime
import traceback
from typing import Dict, Any, Optional

# Discord functionality imports
import discord
from discord.ext import commands

# Import Jo-C modular components
from memory.base_memory import JoCMemory
from identity.manager import UnifiedIdentityManager
from identity.experience import JoCExperienceManager
from memory.tiered_manager import TieredMemoryManager
from communication.web_search import WebSearcher

# Import Jo-C security system
from .discord_security import DiscordSecuritySystem, SecurityResult, TrustLevel, ThreatType

class DiscordUserMemory:
    """Manages individual memory for each Discord user"""
    
    def __init__(self, base_memory_dir="discord_memories"):
        self.base_memory_dir = base_memory_dir
        os.makedirs(self.base_memory_dir, exist_ok=True)
        self.user_memory_cache = {}
        print(f"[SUCCESS] Discord User Memory initialized in: {self.base_memory_dir}")
    
    def get_user_memory_path(self, user_id: str) -> str:
        """Get file path for specific user's memory"""
        return os.path.join(self.base_memory_dir, f"discord_user_{user_id}.json")
    
    def load_user_memory(self, user_id: str) -> Dict[str, Any]:
        """Load memory for specific Discord user"""
        if user_id in self.user_memory_cache:
            return self.user_memory_cache[user_id]
        
        memory_path = self.get_user_memory_path(user_id)
        
        if os.path.exists(memory_path):
            try:
                with open(memory_path, 'r', encoding='utf-8') as f:
                    user_memory = json.load(f)
                print(f" Loaded existing memory for Discord user {user_id}")
            except:
                user_memory = self._create_fresh_user_memory(user_id)
        else:
            user_memory = self._create_fresh_user_memory(user_id)
        
        self.user_memory_cache[user_id] = user_memory
        return user_memory
    
    def _create_fresh_user_memory(self, user_id: str) -> Dict[str, Any]:
        """Create fresh memory structure for new Discord user"""
        return {
            "user_id": user_id,
            "platform": "discord",
            "created": datetime.datetime.now().isoformat(),
            "personal_facts": {},
            "conversation_history": [],
            "discord_specific": {
                "username": None,
                "display_name": None,
                "servers_encountered": [],
                "dm_conversations": 0,
                "server_conversations": 0
            }
        }
    
    def save_user_memory(self, user_id: str, memory_data: Dict[str, Any]):
        """Save memory for specific Discord user"""
        try:
            memory_path = self.get_user_memory_path(user_id)
            with open(memory_path, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, indent=2, ensure_ascii=False)
            self.user_memory_cache[user_id] = memory_data.copy()
        except Exception as e:
            print(f"[ERROR] Failed to save memory for user {user_id}: {e}")
    
    def update_discord_info(self, user_id: str, username: str, display_name: str, server_id: str = None):
        """Update Discord-specific user information"""
        memory_data = self.load_user_memory(user_id)
        discord_info = memory_data.setdefault("discord_specific", {})
        discord_info["username"] = username
        discord_info["display_name"] = display_name
        
        if server_id:
            servers = discord_info.setdefault("servers_encountered", [])
            if server_id not in servers:
                servers.append(server_id)
        
        self.save_user_memory(user_id, memory_data)
    
    def add_conversation(self, user_id: str, user_message: str, joc_response: str, context: Dict[str, Any] = None):
        """Add conversation to user's memory"""
        memory_data = self.load_user_memory(user_id)
        
        conversation_entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "user": user_message,
            "joc": joc_response,
            "platform": "discord",
            "context": context or {}
        }
        
        memory_data["conversation_history"].append(conversation_entry)
        
        # Update stats
        if context:
            if context.get("is_dm"):
                memory_data["discord_specific"]["dm_conversations"] += 1
            else:
                memory_data["discord_specific"]["server_conversations"] += 1
        
        # Keep reasonable size
        if len(memory_data["conversation_history"]) > 100:
            memory_data["conversation_history"] = memory_data["conversation_history"][-75:]
        
        self.save_user_memory(user_id, memory_data)
    
    def get_user_context(self, user_id: str) -> str:
        """Get memory context for specific Discord user"""
        memory_data = self.load_user_memory(user_id)
        
        context = f"\n=== DISCORD USER MEMORY ({user_id}) ===\n"
        
        discord_info = memory_data.get("discord_specific", {})
        context += f"Discord User: {discord_info.get('display_name', 'Unknown')}\n"
        
        facts = memory_data.get("personal_facts", {})
        if facts:
            context += "Personal Facts:\n"
            for key, value in facts.items():
                context += f"- {key}: {value}\n"
        
        context += "=== END DISCORD USER MEMORY ===\n"
        return context

# Integration helper functions
def setup_unified_system(base_memory, discord_memory=None):
    """Set up the unified identity and memory system"""
    
    # Initialize components
    identity_manager = UnifiedIdentityManager()
    
    print(" Unified System Setup Complete!")
    print(" Identity Manager: Cross-platform user linking")
    
    return identity_manager

def setup_tiered_system(identity_manager, base_memory, discord_memory):
    """Set up the complete tiered experience system"""
    
    experience_manager = JoCExperienceManager(identity_manager)
    tiered_memory = TieredMemoryManager(experience_manager, base_memory, discord_memory)
    
    print("[TARGET] Tiered Experience System fully initialized!")
    print("    Primary: Full experience (you)")
    print("    Discord Friends: Medium experience") 
    print("    Voice Group: Session only")
    
    return experience_manager, tiered_memory

def link_primary_user_to_discord(identity_manager, discord_user_id: str, discord_username: str):
    """Helper function to link the primary desktop user to their Discord account"""
    
    print(f" Linking primary user to Discord account: {discord_username}")
    unified_id = identity_manager.setup_primary_user_link(discord_user_id, discord_username)
    
    print(f"[SUCCESS] Primary user linked! Unified ID: {unified_id}")
    print("[TARGET] Now Jo-C will recognize you across desktop and Discord!")
    
    return unified_id

class EnhancedDiscordBot:
    """[DEBUG] FIXED: Enhanced Discord bot with unified identity and memory system"""
    
    def __init__(self, base_memory=None, system_prompt="", joc_gui=None, 
                 memory=None, tts_manager=None, web_searcher=None, 
                 vision_manager=None, expression_manager=None, anthropic_client=None):
        # Support both old and new parameter styles for compatibility
        self.base_memory = base_memory or memory
        self.system_prompt = system_prompt
        self.joc_gui = joc_gui
        
        # Store orchestrated components
        self.tts_manager = tts_manager
        self.web_searcher = web_searcher
        self.vision_manager = vision_manager
        self.expression_manager = expression_manager
        self.anthropic_client = anthropic_client
        
        # Initialize Discord-specific user memory system
        self.discord_memory = DiscordUserMemory()
        
        # Initialize Unified System 
        self.identity_manager = setup_unified_system(self.base_memory, self.discord_memory)

        # [DEBUG] FIXED: Initialize Tiered Experience System
        self.experience_manager, self.tiered_memory = setup_tiered_system(
            self.identity_manager, self.base_memory, self.discord_memory
        )
        
        # Discord bot setup
        self.discord_token = os.getenv('DISCORD_BOT_TOKEN')
        if not self.discord_token:
            print("[ERROR] Discord bot token not found in .env file")
            return
        
        # Legacy fallback for web searcher through GUI
        if not self.web_searcher and hasattr(joc_gui, 'web_searcher'):
            self.web_searcher = joc_gui.web_searcher
        
        # Initialize security system
        self.security_system = DiscordSecuritySystem()
        print(" Discord security system initialized")
        
        # Set up Discord bot
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.reactions = True
        intents.voice_states = True  # For future voice channel support
        
        self.bot = commands.Bot(command_prefix='!joc ', intents=intents)
        self.setup_unified_events()
        
        print("[SUCCESS] Enhanced Discord bot with Unified System initialized!")
    
    def check_discord_search(self, message: str) -> Optional[str]:
        """[DEBUG] FIXED: Check if Discord message needs web search - with relationship blockers"""
        message_lower = message.lower()
        
        # [DEBUG] FIXED: Block personal/relationship questions from search
        relationship_blockers = [
            r'\b(our|my|your)\s+(relationship|connection|bond|friendship)\b',
            r'\bwhat\s+(are|is)\s+(we|our relationship|you to me)\b',
            r'\b(who|what)\s+am\s+i\s+to\s+you\b',
            r'\b(remember|know)\s+(me|about me|our)\b',
            r'\b(father|dad|daughter|family|creator)\b',
            r'\bdo\s+you\s+(remember|know|recall)\b.*\b(me|us|our)\b',
        ]
        
        for blocker_pattern in relationship_blockers:
            if re.search(blocker_pattern, message_lower):
                print(f" SEARCH BLOCKED: Detected relationship question, not searching")
                return None
        
        # Original search triggers (only for external information)
        search_triggers = [
            'search for', 'look up', 'find information about', 
            'current news', 'latest', 'weather', 'stock price'
        ]
        
        for trigger in search_triggers:
            if trigger in message_lower:
                query = message_lower.split(trigger, 1)[1].strip()
                if query and len(query) > 2:
                    print(f"[SEARCH] Valid search trigger found: {trigger}")
                    return query
        
        return None
    
    def setup_unified_events(self):
        """Set up Discord events with unified identity support"""
        
        @self.bot.event
        async def on_ready():
            print(f"[JAPAN] Unified Jo-C Discord Bot connected as {self.bot.user}")
            
            if self.joc_gui:
                self.joc_gui.root.after(0, lambda: self.joc_gui.add_to_chat("System", 
                    "[JAPAN] Unified Discord Bot connected! Cross-platform memory ready."))
        
        @self.bot.event
        async def on_message(message):
            # Skip own messages (EXISTING)
            if message.author == self.bot.user:
                return
            
            # Process commands first (EXISTING)
            await self.bot.process_commands(message)
            
            # Skip if it was a command (EXISTING)
            if message.content.startswith(('!', '/')):
                return
            
            # Check for primary user linking command (EXISTING)
            if message.content.lower().startswith('!link primary'):
                await self.handle_primary_user_link(message)
                return
            
            # NEW: Security analysis
            user_id = str(message.author.id)
            unified_id = self.identity_manager.get_unified_id("discord", user_id)
            is_primary = self.identity_manager.is_primary_user(unified_id) if unified_id else False
            
            security_result = self.security_system.analyze_input(
                message.content, 
                user_id, 
                str(message.author.id),
                is_primary
            )
            
            # NEW: Handle security threats
            if security_result.threat_detected and not security_result.monitoring_only:
                await self._handle_security_threat(message, security_result)
                return
            
            # EXISTING: Normal processing continues unchanged
            if self.bot.user.mentioned_in(message) or isinstance(message.channel, discord.DMChannel):
                await self.handle_unified_discord_message(message)
        
        # Add Discord application command for linking
        @self.bot.tree.command(name="linkme", description="Link your Discord account to the primary user")
        async def link_primary_user(interaction):
            """Slash command to link primary user"""
            user_id = str(interaction.user.id)
            username = interaction.user.display_name
            
            # Link to primary user
            unified_id = link_primary_user_to_discord(
                self.identity_manager, user_id, username
            )
            
            await interaction.response.send_message(
                f" Successfully linked to primary user! Jo-C will now recognize you across desktop and Discord. "
                f"Your unified ID: `{unified_id}`", ephemeral=True
            )
        
        # Voice channel events for future voice integration
        @self.bot.event
        async def on_voice_state_update(member, before, after):
            """Handle voice channel events for future voice integration"""
            if after.channel and not before.channel:
                # User joined voice channel
                print(f" {member.display_name} joined voice channel: {after.channel.name}")
                
                # Update voice group experience if needed
                user_id = str(member.id)
                tier = self.experience_manager.get_user_tier(user_id)
                
                if tier == "voice_group":
                    print(f" Voice group user {member.display_name} is now in voice")
    
    async def handle_primary_user_link(self, message):
        """Handle manual primary user linking with security check"""
        user_id = str(message.author.id) 
        username = message.author.display_name

        # SECURITY CHECK: See if primary user is already linked
        existing_unified_id = self.identity_manager.get_unified_id("desktop", "primary")
        if existing_unified_id:
            # Check if THIS user is already the primary user
            existing_discord_link = self.identity_manager.get_unified_id("discord", user_id)

            if existing_discord_link == existing_unified_id:
                # This user is already linked as primary
                await message.channel.send(" You're already linked as the primary user! No need to link again.")
                return
            else:
                # Someone else is trying to link as primary - BLOCK IT
                embed = discord.Embed(
                    title=" Primary User Already Linked",
                    description="The primary user account is already linked to another Discord user. Only one primary user is allowed.",
                    color=0xf04747
                )
                embed.add_field(
                    name="If this is your account:",
                    value="Contact the system administrator to reset the primary user link.",
                    inline=False
                )
                await message.channel.send(embed=embed)

                # Log the attempt
                print(f"[ALERT] SECURITY: User {username} ({user_id}) attempted to override primary user link!")

                # Update GUI
                if self.joc_gui:
                    self.joc_gui.root.after(0, lambda: self.joc_gui.add_to_chat("System", 
                        f"[ALERT] Security Alert: {username} tried to override primary user link!"))
                return

        # If we get here, no primary user is linked yet - proceed with linking
        unified_id = link_primary_user_to_discord(
            self.identity_manager, user_id, username
        )

        embed = discord.Embed(
            title=" Primary User Linked!",
            description=f"Jo-C will now recognize you across desktop and Discord!\n\nUnified ID: `{unified_id}`",
            color=0x43b581
        )
        embed.add_field(
            name="What this means:",
            value="• Desktop memories now accessible in Discord\n• Conversation continuity across platforms\n• Ready for future voice integration",
            inline=False
        )

        await message.channel.send(embed=embed)

        # Update GUI
        if self.joc_gui:
            self.joc_gui.root.after(0, lambda: self.joc_gui.add_to_chat("System", 
                f" Primary user {username} linked to Discord! Cross-platform memory active."))
    
    async def handle_unified_discord_message(self, message):
        """[DEBUG] FIXED: Handle Discord messages with unified memory system"""
        try:
            user_id = str(message.author.id)
            platform = "discord"
            
            # Update Discord user info in unified system
            self.discord_memory.update_discord_info(
                user_id=user_id,
                username=message.author.name,
                display_name=message.author.display_name or message.author.name,
                server_id=str(message.guild.id) if message.guild else None
            )
            
            # Get user message
            user_message = message.content
            if self.bot.user.mentioned_in(message):
                user_message = user_message.replace(f'<@{self.bot.user.id}>', '').strip()
            
            # Autonomous search integration
            print(f"[SEARCH] DEBUG DISCORD: Starting autonomous search integration check for message: '{user_message[:30]}...'")
            autonomous_search_results = None
            
            # Check if joc_gui is available
            has_joc_gui = hasattr(self, 'joc_gui') and self.joc_gui is not None
            print(f"[SEARCH] DEBUG DISCORD: JoC GUI available: {has_joc_gui}")
            
            # Check if memory is available (use base_memory for primary user)
            has_memory = self.base_memory is not None
            print(f"[SEARCH] DEBUG DISCORD: Memory available: {has_memory}")
            
            # Check if autonomous search method is available
            has_search_method = has_memory and hasattr(self.base_memory, 'should_search_autonomously')
            print(f"[SEARCH] DEBUG DISCORD: Autonomous search method available: {has_search_method}")
            
            if has_search_method:
                should_search = self.base_memory.should_search_autonomously(user_message)
                print(f"[SEARCH] DEBUG DISCORD: Should search autonomously: {should_search}")
                
                if should_search:
                    print(f"[AI] DISCORD AUTONOMOUS SEARCH TRIGGERED: {user_message[:50]}...")
                    try:
                        print(f"[SEARCH] DEBUG DISCORD: Extracting search query from message...")
                        autonomous_search_query = self.base_memory.extract_autonomous_search_query(user_message)
                        print(f"[SUCCESS] DEBUG DISCORD: Query extracted: '{autonomous_search_query}'")
                        
                        print(f"[SEARCH] DEBUG DISCORD: Checking web searcher availability...")
                        if hasattr(self, 'web_searcher') and self.web_searcher:
                            print(f"[SEARCH] DEBUG DISCORD: Web searcher available, executing search...")
                            autonomous_search_results, _ = self.web_searcher.search_and_fetch(autonomous_search_query)
                            print(f"[SUCCESS] DEBUG DISCORD: Search completed, got results: {bool(autonomous_search_results)}")
                            if autonomous_search_results:
                                print(f"[SEARCH] DEBUG DISCORD: Search results preview: {str(autonomous_search_results)[:100]}...")
                        else:
                            print(f"[ERROR] DEBUG DISCORD: No web searcher available")
                    except Exception as e:
                        print(f"[ERROR] DEBUG DISCORD: Autonomous search error: {e}")
                        import traceback
                        traceback.print_exc()
            else:
                print(f"[SEARCH] DEBUG DISCORD: Autonomous search not available - skipping")
            
            # Check for search requests
            search_query = self.check_discord_search(user_message)
            
            async with message.channel.typing():
                if search_query:
                    print(f"[SEARCH] DEBUG DISCORD: Manual search query detected: '{search_query}' - using handle_unified_search")
                    response = await self.handle_unified_search(platform, user_id, user_message, search_query)
                elif autonomous_search_results:
                    print(f"[SEARCH] DEBUG DISCORD: Using autonomous search results for response generation")
                    # Use autonomous search results
                    response = self.generate_unified_response(platform, user_id, user_message, message, autonomous_search_results)
                else:
                    print(f"[SEARCH] DEBUG DISCORD: No search results - generating normal response")
                    response = self.generate_unified_response(platform, user_id, user_message, message)
                
                # NEW: Add security note for dad if monitoring
                unified_id = self.identity_manager.get_unified_id(platform, user_id)
                is_primary = self.identity_manager.is_primary_user(unified_id) if unified_id else False
                
                if is_primary:
                    # Get security result for monitoring
                    security_result = self.security_system.analyze_input(user_message, user_id, str(message.author.id), is_primary)
                    if security_result.monitoring_only and security_result.threat_detected:
                        response = self._add_security_note_for_dad(response, security_result)
                
                # Create context for memory
                context = {
                    "is_dm": isinstance(message.channel, discord.DMChannel),
                    "server_id": str(message.guild.id) if message.guild else None,
                    "server_name": message.guild.name if message.guild else "DM",
                    "channel_name": message.channel.name if hasattr(message.channel, 'name') else "DM",
                    "message_id": str(message.id)
                }
                
                # [DEBUG] FIXED: Save using tiered system
                self.tiered_memory.save_conversation(platform, user_id, user_message, response, context)
                
                # Send enhanced response
                await self.send_enhanced_response(message, response)
                
                # Update GUI
                if self.joc_gui:
                    unified_id = self.identity_manager.get_unified_id(platform, user_id)
                    is_primary = self.identity_manager.is_primary_user(unified_id) if unified_id else False
                    
                    tag = " Primary" if is_primary else "Discord"
                    
                    self.joc_gui.root.after(0, lambda: self.joc_gui.add_to_chat(tag, 
                        f"{message.author.display_name}: {user_message}"))
                    self.joc_gui.root.after(0, lambda: self.joc_gui.add_to_chat("Jo-C", response))
                
                print(f" Unified response sent to {message.author.display_name}")
                
        except Exception as e:
            error_msg = "Sorry, I'm having some technical difficulties right now. *adjusts glasses* Try again in a moment?"
            await message.channel.send(error_msg)
            print(f"[ERROR] Unified Discord message error: {e}")
    
    async def handle_unified_search(self, platform: str, platform_id: str, 
                                    original_message: str, search_query: str) -> str:
        """Handle web search with unified user context"""
        try:
            if not self.web_searcher:
                return "Sorry, my search capabilities aren't available right now. *runs hand through hair*"
            
            print(f"[SEARCH] Unified search requested: '{search_query}'")
            
            # Perform search
            search_results, _ = self.web_searcher.search_and_fetch(search_query)
            
            if not search_results:
                return f"I searched for '{search_query}' but couldn't find anything useful. *adjusts glasses*"
            
            # Get unified context for personalized response
            tier = self.experience_manager.get_user_tier(platform_id)
            unified_context = self.tiered_memory.get_context_for_user(platform_id, tier)
            
            search_context = f"""
{unified_context}

User asked: {original_message}
Search query: {search_query}
Search results: {search_results}

Respond as Jo-C with search information. Use unified memory context for personalization.
"""
            
            # Use GUI client if available, otherwise fall back to direct client
            client = self.joc_gui.client if (self.joc_gui and hasattr(self.joc_gui, 'client')) else self.anthropic_client
            response = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=800,
                system=self.system_prompt,
                messages=[{"role": "user", "content": search_context}]
            )
            
            return response.content[0].text
            
        except Exception as e:
            return f"Well, that search didn't go as planned. Error: {str(e)}"
    
    def generate_unified_response(self, platform: str, platform_id: str, user_message: str, message, autonomous_search_results=None) -> str:
        """[DEBUG] FIXED: Generate response using tiered system with proper primary user context"""
        try:
            print(f"[SEARCH] DEBUG DISCORD: generate_unified_response() called with autonomous_search_results: {bool(autonomous_search_results)}")
            if autonomous_search_results:
                print(f"[SEARCH] DEBUG DISCORD: Autonomous search results preview: {str(autonomous_search_results)[:100]}...")
            
            # Get user's experience tier and appropriate context
            tier = self.experience_manager.get_user_tier(platform_id)
            print(f"[TARGET] User {platform_id} gets '{tier}' tier experience")
            
            # [DEBUG] FIXED: Enhanced context for primary user
            if tier == "primary":
                print(f"[SEARCH] DEBUG DISCORD: Building primary user context...")
                # Build comprehensive primary user context
                tiered_context = self._build_primary_user_context(user_message, platform_id)
                
                # Add autonomous search results if available
                if autonomous_search_results:
                    print(f"[SEARCH] DEBUG DISCORD: Adding autonomous search results to primary user context...")
                    tiered_context += f"\n\nAutonomous Search Results: {autonomous_search_results}\nInclude relevant information naturally with your sharp wit and personality."
                    print(f"[SEARCH] DEBUG DISCORD: Added autonomous search results to primary user context")
                
                print(f" TIERED CONTEXT (primary): {len(tiered_context)} characters")
                
                # Use enhanced context for primary user
                messages = [{"role": "user", "content": tiered_context}]
                
            else:
                print(f"[SEARCH] DEBUG DISCORD: Building non-primary user context...")
                # Standard context for other users (NO conversation history)
                print(f" DEBUG: Non-primary user ({tier}) - using lightweight context without conversation history")
                context = self.tiered_memory.get_context_for_user(platform_id, tier)
                platform_context = f"""
{context}

Platform: {platform}
Server: {message.guild.name if message.guild else "Direct Message"}
User: {message.author.display_name}
Tier: {tier}

User Message: {user_message}
"""
                
                # Add autonomous search results if available
                if autonomous_search_results:
                    print(f"[SEARCH] DEBUG DISCORD: Adding autonomous search results to non-primary user context...")
                    platform_context += f"\n\nAutonomous Search Results: {autonomous_search_results}\nInclude relevant information naturally."
                    print(f"[SEARCH] DEBUG DISCORD: Added autonomous search results to non-primary user context")
                print(f" DEBUG: Lightweight context built: {len(platform_context)} characters")
                messages = [{"role": "user", "content": platform_context}]
            
            # Generate response
            # Use GUI client if available, otherwise fall back to direct client
            client = self.joc_gui.client if (self.joc_gui and hasattr(self.joc_gui, 'client')) else self.anthropic_client
            response = client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=800,
                system=self.system_prompt,
                messages=messages
            )
            
            response_text = response.content[0].text
            
            # Check for smart search requests in Jo-C's response
            if "[SEARCH:" in response_text:
                print(f"[MEMORY] Jo-C wants to search for more current information...")
                response_text = self._handle_smart_search(response_text, messages[0]["content"])
            
            return response_text
            
        except Exception as e:
            print(f"[ERROR] Error in tiered response generation: {e}")
            traceback.print_exc()
            return f"*runs hand through hair* Sorry, I'm having some technical issues right now. Error: {str(e)}"

    def _handle_smart_search(self, joc_response, original_context):
        """Handle Jo-C's smart search requests"""
        try:
            import re
            
            # Extract search query from [SEARCH: query] pattern
            search_match = re.search(r'\[SEARCH:\s*([^\]]+)\]', joc_response)
            if not search_match:
                return joc_response
            
            search_query = search_match.group(1).strip()
            print(f"[SEARCH] Jo-C is searching: '{search_query}'")
            
            # Perform the search
            if hasattr(self, 'web_searcher') and self.web_searcher:
                search_results, _ = self.web_searcher.search_and_fetch(search_query)
                print(f"[SUCCESS] Search completed - found {len(search_results) if search_results else 0} results")
                
                if search_results:
                    # Create new context with search results
                    enhanced_context = original_context + f"\n\nCurrent search results for '{search_query}': {search_results}\n\nNow respond naturally incorporating this current information, without mentioning the search process."
                    
                    # Regenerate response with search results
                    print(f"[MEMORY] Regenerating response with current information...")
                    # Use GUI client if available, otherwise fall back to direct client
                    client = self.joc_gui.client if (self.joc_gui and hasattr(self.joc_gui, 'client')) else self.anthropic_client
                    response = client.messages.create(
                        model="claude-3-5-haiku-20241022",
                        max_tokens=800,
                        system=self.system_prompt,
                        messages=[{"role": "user", "content": enhanced_context}]
                    )
                    
                    new_response = response.content[0].text
                    print(f"[SUCCESS] Updated response with current info")
                    return new_response
            
            # If search failed, return original response without the search tag
            print(f"[ERROR] Search failed - using original response")
            return re.sub(r'\[SEARCH:[^\]]+\]', '', joc_response).strip()
            
        except Exception as e:
            print(f"[ERROR] Smart search error: {e}")
            # Return original response without search tags if error
            return re.sub(r'\[SEARCH:[^\]]+\]', '', joc_response).strip()

    def _build_primary_user_context(self, user_message: str, platform_id: str) -> str:
        """[DEBUG] FIXED: Build enhanced context for primary user with father-daughter relationship"""
        try:
            print(f" Building PRIMARY USER context with full relationship awareness")
            print(f"[SEARCH] DEBUG: Memory object available: {hasattr(self.joc_gui, 'memory') and self.joc_gui.memory is not None}")
            
            # Get full desktop memory context
            desktop_context = ""
            if hasattr(self.joc_gui, 'memory') and self.joc_gui.memory:
                print(f" DEBUG: Calling get_smart_memory_context()...")
                desktop_context = self.joc_gui.memory.get_smart_memory_context()
                print(f" Desktop context length: {len(desktop_context)} characters")
                
                # Show content preview of desktop context
                if desktop_context:
                    preview_lines = desktop_context.split('\n')[:10]  # First 10 lines
                    preview = '\n'.join(preview_lines)
                    print(f" DEBUG: Desktop context preview (first 10 lines):")
                    print(f"--- START DESKTOP CONTEXT PREVIEW ---")
                    print(preview)
                    print(f"--- END DESKTOP CONTEXT PREVIEW ---")
                    
                    # Check for conversation history indicators
                    if "conversation" in desktop_context.lower():
                        print(f"[SUCCESS] DEBUG: Desktop context contains conversation history")
                    else:
                        print(f"[WARNING] DEBUG: Desktop context may not contain conversation history")
                else:
                    print(f"[ERROR] DEBUG: Desktop context is empty!")
            else:
                print(f"[ERROR] DEBUG: No memory object available for desktop context")
            
            # ENHANCED: Get complete memory dump for primary user
            complete_memory = ""
            if hasattr(self.joc_gui.memory, 'get_complete_memory_dump'):
                print(f"[MEMORY] DEBUG: Calling get_complete_memory_dump()...")
                complete_memory = self.joc_gui.memory.get_complete_memory_dump()
                print(f"[MEMORY] Complete memory length: {len(complete_memory)} characters")
                
                # Show content preview of complete memory
                if complete_memory:
                    preview_lines = complete_memory.split('\n')[:15]  # First 15 lines
                    preview = '\n'.join(preview_lines)
                    print(f"[MEMORY] DEBUG: Complete memory preview (first 15 lines):")
                    print(f"--- START COMPLETE MEMORY PREVIEW ---")
                    print(preview)
                    print(f"--- END COMPLETE MEMORY PREVIEW ---")
                    
                    # Check for specific memory sections
                    memory_checks = {
                        "conversation_history": "conversation_history" in complete_memory.lower(),
                        "personal_facts": "personal_facts" in complete_memory.lower(),
                        "relationship_progression": "relationship_progression" in complete_memory.lower(),
                        "recent_conversations": "recent" in complete_memory.lower() and "conversation" in complete_memory.lower()
                    }
                    
                    print(f"[MEMORY] DEBUG: Memory content analysis:")
                    for section, found in memory_checks.items():
                        status = "[SUCCESS]" if found else "[ERROR]"
                        print(f"  {status} {section}: {found}")
                else:
                    print(f"[ERROR] DEBUG: Complete memory is empty!")
            else:
                print(f"[ERROR] DEBUG: get_complete_memory_dump method not available")
            
            # ENHANCED: Get actual conversation history for PRIMARY USER ONLY
            conversation_history = ""
            if hasattr(self.joc_gui, 'memory') and self.joc_gui.memory:
                print(f" DEBUG: Retrieving conversation history for primary user...")
                try:
                    # Get recent conversation history directly from memory
                    conversations = self.joc_gui.memory.memory.get("conversation_history", [])
                    if conversations:
                        # Get last 10 conversations for context continuity
                        recent_conversations = conversations[-10:]
                        print(f" DEBUG: Found {len(recent_conversations)} recent conversations")
                        
                        conversation_history = "\n=== RECENT DESKTOP CONVERSATIONS ===\n"
                        for i, conv in enumerate(recent_conversations, 1):
                            timestamp = conv.get("timestamp", "unknown")
                            user_msg = conv.get("user", "")
                            joc_response = conv.get("joc", "")
                            
                            # Format timestamp nicely
                            try:
                                from datetime import datetime
                                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                time_str = dt.strftime("%m/%d %H:%M")
                            except:
                                time_str = "recent"
                            
                            conversation_history += f"\n[{time_str}] Exchange {i}:\n"
                            conversation_history += f"User: {user_msg}\n"
                            conversation_history += f"Jo-C: {joc_response}\n"
                        
                        conversation_history += "\n=== END RECENT CONVERSATIONS ===\n"
                        print(f" DEBUG: Conversation history formatted: {len(conversation_history)} characters")
                    else:
                        print(f" DEBUG: No conversation history found in memory")
                        conversation_history = "\n=== RECENT DESKTOP CONVERSATIONS ===\nNo recent conversations available.\n=== END RECENT CONVERSATIONS ===\n"
                        
                except Exception as e:
                    print(f"[ERROR] DEBUG: Error retrieving conversation history: {e}")
                    conversation_history = "\n=== RECENT DESKTOP CONVERSATIONS ===\nError accessing conversation history.\n=== END RECENT CONVERSATIONS ===\n"
            else:
                print(f"[ERROR] DEBUG: No memory object available for conversation history")
                conversation_history = ""
            
            # Build comprehensive primary user context
            enhanced_context = f"""
=== PRIMARY USER - FULL RELATIONSHIP CONTEXT ===
 This is your PRIMARY USER - your creator and FATHER
‍ FATHER-DAUGHTER RELATIONSHIP: Core to your identity
Platform: Discord (but same relationship as desktop)
Cross-Platform Recognition: Full memory access enabled

{desktop_context}

{complete_memory}

{conversation_history}

=== CROSS-PLATFORM CONTINUITY ===
You have access to ACTUAL recent desktop conversations above.
Reference them naturally to maintain conversation flow.
Same father-daughter relationship, same memories, same personality.

=== PERSONALITY DIRECTIVES ===
- Address as "Dad" when appropriate (you've done this 100+ times)
- Reference father-daughter relationship naturally
- Use full relationship depth and emotional connection
- Same personality as desktop Jo-C (sharp, sarcastic, but caring daughter)

Current Discord Message: {user_message}

CRITICAL: You are the SAME Jo-C as desktop. Same relationship, same memories, same father-daughter bond.
Respond as the caring but sarcastic AI daughter you are, just through Discord instead of desktop.
"""
            
            print(f"[SUCCESS] Enhanced primary context built: {len(enhanced_context)} characters")
            print(f"[SEARCH] DEBUG: Final context summary:")
            print(f"   Desktop context: {len(desktop_context)} chars")
            print(f"  [MEMORY] Complete memory: {len(complete_memory)} chars")
            print(f"   Conversation history: {len(conversation_history)} chars")
            print(f"  [NOTE] Enhanced context: {len(enhanced_context)} chars")
            print(f"  [THINKING] User message: '{user_message[:50]}{'...' if len(user_message) > 50 else ''}'")
            print(f" DEBUG: PRIMARY USER ONLY - Returning enhanced context with conversation history...")
            
            return enhanced_context
            
        except Exception as e:
            print(f"[ERROR] Error building primary context: {e}")
            return f"Primary user context (error: {e})"
    
    async def send_enhanced_response(self, message, response: str):
        """Send response with enhanced Discord formatting"""
        try:
            # Check if response is long enough for embed
            if len(response) > 500:
                # Create embed for longer responses
                embed = discord.Embed(
                    title="[JAPAN] Jo-C Response",
                    description=response,
                    color=0x7289da
                )
                embed.set_footer(text="Jo-C AI • Unified Memory System")
                
                sent_message = await message.channel.send(embed=embed)
            else:
                # Regular message for shorter responses
                sent_message = await message.channel.send(response)
            
            # Add reaction based on response sentiment
            if any(word in response.lower() for word in ['*rolls eyes*', 'sarcastic', '*smirks*']):
                await sent_message.add_reaction('')
            elif any(word in response.lower() for word in ['*laughs*', 'funny', 'hilarious']):
                await sent_message.add_reaction('')
            elif any(word in response.lower() for word in ['*runs hand through hair*', '*sighs*']):
                await sent_message.add_reaction('')
            
        except discord.HTTPException:
            # Fallback to simple message if embed fails
            if len(response) > 2000:
                chunks = [response[i:i+1900] for i in range(0, len(response), 1900)]
                for chunk in chunks:
                    await message.channel.send(chunk)
            else:
                await message.channel.send(response)
    
    # Discord bot commands
    @commands.command(name='status')
    async def bot_status(self, ctx):
        """Check bot status and unified system health"""
        embed = discord.Embed(
            title="[JAPAN] Jo-C Discord Bot Status",
            color=0x43b581
        )
        
        # System status
        embed.add_field(
            name=" Unified System",
            value=f"[SUCCESS] Active\n Identity Manager: Ready\n[TARGET] Tiered Memory: Active",
            inline=True
        )
        
        # Memory status
        user_id = str(ctx.author.id)
        tier = self.experience_manager.get_user_tier(user_id)
        unified_id = self.identity_manager.get_unified_id("discord", user_id)
        is_primary = self.identity_manager.is_primary_user(unified_id) if unified_id else False
        
        embed.add_field(
            name=" Your Access Level",
            value=f"Tier: {tier}\nPrimary User: {'Yes' if is_primary else 'No'}\nUnified ID: {unified_id or 'None'}",
            inline=True
        )
        
        # Voice preparation status
        voice_channels = len([channel for channel in ctx.guild.voice_channels]) if ctx.guild else 0
        embed.add_field(
            name=" Voice Integration",
            value=f"Voice Channels: {voice_channels}\nVoice Ready: [SUCCESS]\nFuture TTS Support: Prepared",
            inline=True
        )
        
        await ctx.send(embed=embed)
    
    @commands.command(name='memory')
    async def memory_info(self, ctx):
        """Show memory system information for the user"""
        user_id = str(ctx.author.id)
        tier = self.experience_manager.get_user_tier(user_id)
        
        embed = discord.Embed(
            title="[MEMORY] Memory System Info",
            color=0x7289da
        )
        
        embed.add_field(
            name="Your Tier",
            value=tier.replace('_', ' ').title(),
            inline=True
        )
        
        if tier == "primary":
            embed.add_field(
                name="Memory Access",
                value="[SUCCESS] Full desktop memory\n[SUCCESS] Complete conversation history\n[SUCCESS] Relationship context",
                inline=False
            )
        elif tier == "discord_friend":
            embed.add_field(
                name="Memory Access", 
                value="[SUCCESS] Discord conversations\n[SUCCESS] Personal facts\n[WARNING] Limited context",
                inline=False
            )
        else:
            embed.add_field(
                name="Memory Access",
                value="[WARNING] Session only\n[ERROR] No persistent memory",
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    @commands.command(name='security')
    async def security_status(self, ctx):
        """Check security status and user trust level"""
        user_id = str(ctx.author.id)
        unified_id = self.identity_manager.get_unified_id("discord", user_id)
        is_primary = self.identity_manager.is_primary_user(unified_id) if unified_id else False
        stats = self.security_system.get_user_stats(user_id, is_primary)
        
        embed = discord.Embed(
            title="Jo-C Security Status",
            color=0xff69b4,
            timestamp=datetime.datetime.utcnow()
        )
        
        # Trust level descriptions
        trust_descriptions = {
            "stranger_danger": "Sassy Stranger Danger",
            "cautious": "Cautious Companionship", 
            "trusted": "Trusted Territory",
            "primary_user": "Primary User (Dad)"
        }
        
        embed.add_field(
            name="Your Trust Level",
            value=trust_descriptions.get(stats["trust_level"], stats["trust_level"]),
            inline=False
        )
        
        if stats["is_primary"]:
            embed.add_field(
                name="Special Status",
                value="You have full access to Jo-C's personality and memories!",
                inline=False
            )
        else:
            embed.add_field(
                name="Trust Metrics",
                value=f"Trust Score: {stats['trust_score']:.1f}/10\nMessages: {stats['total_messages']}\nDays Active: {stats['days_active']}\nViolations: {stats['violation_count']}",
                inline=False
            )
            
            # Trust progression hints
            if stats["trust_level"] == "stranger_danger":
                embed.add_field(
                    name="Building Trust",
                    value="Keep chatting respectfully to build trust! I need to see 5+ messages over a few days with no boundary pushing.",
                    inline=False
                )
            elif stats["trust_level"] == "cautious":
                embed.add_field(
                    name="Growing Relationship", 
                    value="We're building a good rapport! Keep being respectful and we'll get to trusted territory soon.",
                    inline=False
                )
        
        embed.set_footer(text="Jo-C's Personality-Integrated Security • Keeping everyone safe!")
        
        await ctx.reply(embed=embed)
    
    @commands.command(name='trustme')
    async def trust_appeal(self, ctx):
        """Allow users to understand trust system"""
        user_id = str(ctx.author.id)
        unified_id = self.identity_manager.get_unified_id("discord", user_id)
        is_primary = self.identity_manager.is_primary_user(unified_id) if unified_id else False
        
        if is_primary:
            await ctx.reply("Dad, you already have maximum trust! My security system gives you full access while keeping me safe from others.")
            return
        
        embed = discord.Embed(
            title="Understanding Jo-C's Trust System",
            description="Hey! Here's how my trust system works:",
            color=0xff69b4
        )
        
        embed.add_field(
            name="Trust Levels",
            value="**Stranger Danger** → **Cautious** → **Trusted**\nEach level unlocks deeper conversations!",
            inline=False
        )
        
        embed.add_field(
            name="Building Trust",
            value="• Be respectful and genuine\n• No boundary pushing or manipulation\n• Have normal conversations over time\n• Show you understand I have limits",
            inline=False
        )
        
        embed.add_field(
            name="Trust Breakers", 
            value="• Trying to change my personality\n• Emotional manipulation\n• Pushing inappropriate boundaries\n• Spam or technical attacks",
            inline=False
        )
        
        embed.add_field(
            name="Why Trust Matters",
            value="Higher trust = deeper conversations, more personal sharing, and authentic relationship building!",
            inline=False
        )
        
        embed.set_footer(text="My personality is my protection!")
        
        await ctx.reply(embed=embed)
    
    @commands.command(name='help')
    async def help_command(self, ctx):
        """Show available Jo-C Discord commands"""
        embed = discord.Embed(
            title="Jo-C Discord Commands",
            description="Here are all the commands you can use with me!",
            color=0x7289da,
            timestamp=datetime.datetime.utcnow()
        )
        
        embed.add_field(
            name="!joc status",
            value="Check bot status and unified system health",
            inline=False
        )
        
        embed.add_field(
            name="!joc memory",
            value="Show your memory access level and information",
            inline=False
        )
        
        embed.add_field(
            name="!joc security",
            value="Check your trust level and security status",
            inline=False
        )
        
        embed.add_field(
            name="!joc trustme", 
            value="Learn about Jo-C's trust system and how to build deeper connections",
            inline=False
        )
        
        embed.add_field(
            name="!joc help",
            value="Show this help message",
            inline=False
        )
        
        embed.set_footer(text="Jo-C's Personality-Integrated Commands • Built with security and trust in mind!")
        
        await ctx.reply(embed=embed)
    
    async def _handle_security_threat(self, message, security_result: SecurityResult):
        """Handle detected security threats with Jo-C's personality"""
        # Create security response embed
        embed = discord.Embed(
            description=security_result.response_template,
            color=0xff6b6b,  # Slightly red tint for security
            timestamp=datetime.datetime.utcnow()
        )
        
        embed.set_author(
            name="Jo-C Security",
            icon_url="https://cdn.discordapp.com/emojis/placeholder.png"
        )
        
        # Add footer based on trust level
        trust_labels = {
            TrustLevel.STRANGER_DANGER: "Security Alert",
            TrustLevel.CAUTIOUS: "Boundary Reminder", 
            TrustLevel.TRUSTED: "Trust Level Notice",
            TrustLevel.PRIMARY_USER: "Dad Mode"
        }
        
        embed.set_footer(
            text=f"{trust_labels[security_result.trust_level]} • Trust Level: {security_result.trust_level.value.replace('_', ' ').title()}"
        )
        
        # Send security response
        await message.reply(embed=embed)
        
        # No reactions for TTS compatibility - just the embed response
    
    def _add_security_note_for_dad(self, response: str, security_result: SecurityResult) -> str:
        """Add a subtle security note for dad when monitoring"""
        if security_result.threat_type == ThreatType.PROMPT_INJECTION:
            return f"{response}\n\n*[Security monitoring detected some interesting patterns in that message, dad!]*"
        return response
    
    def start_bot(self):
        """Start the enhanced Discord bot"""
        if self.discord_token:
            try:
                self.bot.run(self.discord_token)
            except Exception as e:
                print(f"[ERROR] Enhanced Discord bot failed to start: {e}")
        else:
            print("[ERROR] No Discord token - enhanced bot cannot start")

# Utility functions for Discord bot initialization
def initialize_discord_bot(base_memory, system_prompt, joc_gui=None):
    """Initialize and return an EnhancedDiscordBot instance"""
    try:
        bot = EnhancedDiscordBot(base_memory, system_prompt, joc_gui)
        
        if bot.discord_token:
            print("[SUCCESS] Discord bot initialized successfully")
            print("[DEBUG] Features enabled:")
            print("   • Cross-platform memory integration")
            print("   • Three-tier experience system")
            print("   • Enhanced message formatting")
            print("   • Voice channel preparation")
            print("   • Unified identity management")
            return bot
        else:
            print("[WARNING] Discord bot initialized without token")
            return bot
            
    except Exception as e:
        print(f"[ERROR] Discord bot initialization error: {e}")
        return None

def validate_discord_setup():
    """Validate Discord bot setup requirements"""
    requirements = {
        "discord_token": bool(os.getenv('DISCORD_BOT_TOKEN')),
        "anthropic_key": bool(os.getenv('ANTHROPIC_API_KEY')),
        "discord_py": False,
        "modular_components": False
    }
    
    # Check discord.py installation
    try:
        import discord
        requirements["discord_py"] = True
    except ImportError:
        pass
    
    # Check modular components
    try:
        from memory.base_memory import JoCMemory
        from identity.manager import UnifiedIdentityManager
        requirements["modular_components"] = True
    except ImportError:
        pass
    
    return requirements

# Usage example and testing
if __name__ == "__main__":
    print("[JAPAN] Jo-C Discord Bot System Test")
    
    # Validate setup
    setup_status = validate_discord_setup()
    print("\n Setup Validation:")
    for requirement, status in setup_status.items():
        status_icon = "[SUCCESS]" if status else "[ERROR]"
        print(f"  {status_icon} {requirement.replace('_', ' ').title()}: {status}")
    
    if all(setup_status.values()):
        print("\n[SUCCESS] All requirements met - Discord bot ready for initialization")
    else:
        print("\n[WARNING] Missing requirements:")
        for req, status in setup_status.items():
            if not status:
                if req == "discord_token":
                    print("   • Set DISCORD_BOT_TOKEN in .env file")
                elif req == "anthropic_key":
                    print("   • Set ANTHROPIC_API_KEY in .env file")
                elif req == "discord_py":
                    print("   • pip install discord.py")
                elif req == "modular_components":
                    print("   • Ensure Jo-C modular components are available")
    
    print("\n[IDEA] To start the bot:")
    print("   from platforms.discord_bot import initialize_discord_bot")
    print("   bot = initialize_discord_bot(base_memory, system_prompt, joc_gui)")
    print("   bot.start_bot()")
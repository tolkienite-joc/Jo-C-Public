#!/usr/bin/env python3
"""
JoCMemory Base Class - Extracted from joc_complete_code.py
========================================================
Complete JoCMemory class with all 1,381 lines and functionality preserved.
This is the core memory system for Jo-C AI with advanced learning capabilities.
"""

import datetime
import os
import json
import shutil
import re
from typing import Dict, Any, Optional

class JoCMemory:
    def __init__(self):
        self.memory_file = os.path.join(os.getcwd(),"joc_memory.json")
        self.summaries_file = os.path.join(os.getcwd(),"joc_conversation_summaries.json")
        self.analytics_file = os.path.join(os.getcwd(),"joc_memory_analytics.json")
        
        # ADDED: Backup system for reliability
        self.backup_dir = os.path.join(os.getcwd(),"memory_backups")
        os.makedirs(self.backup_dir, exist_ok=True)
        
        # Enhanced memory tracking (PRESERVED)
        self.conversation_count = 0
        self.session_start = datetime.datetime.now().isoformat()
        
        # FIXED: Load memory with robust error handling
        self.load_memory()
        
    def load_memory(self):
        """COMPLETE: Load enhanced persistent memory with recovery - ALL FEATURES RESTORED"""
        try:
            # Try to load main memory
            if os.path.exists(self.memory_file):
                try:
                    with open(self.memory_file, "r", encoding='utf-8') as f:
                        self.memory = json.load(f)
                except (json.JSONDecodeError, UnicodeDecodeError) as e:
                    print(f"[WARNING] Memory file corrupted, attempting repair: {e}")
                    self.memory = self._repair_memory_file(self.memory_file)
            else:
                self.memory = self._create_empty_memory()
            
            # Try to load conversation summaries
            if os.path.exists(self.summaries_file):
                try:
                    with open(self.summaries_file, "r", encoding='utf-8') as f:
                        self.summaries = json.load(f)
                except (json.JSONDecodeError, UnicodeDecodeError) as e:
                    print(f"[WARNING] Summaries file corrupted, creating new: {e}")
                    self.summaries = {"daily_summaries": [], "topic_summaries": {}, "relationship_milestones": []}
            else:
                self.summaries = {"daily_summaries": [], "topic_summaries": {}, "relationship_milestones": []}
            
            # Try to load analytics
            if os.path.exists(self.analytics_file):
                try:
                    with open(self.analytics_file, "r", encoding='utf-8') as f:
                        self.analytics = json.load(f)
                except (json.JSONDecodeError, UnicodeDecodeError) as e:
                    print(f"[WARNING] Analytics file corrupted, creating new: {e}")
                    self.analytics = self._create_empty_analytics()
            else:
                self.analytics = self._create_empty_analytics()
                
        except Exception as e:
            print(f"[ERROR] Critical memory loading error: {e}")
            print("[DEBUG] Attempting emergency recovery...")
            self._emergency_recovery()
            
    def _repair_memory_file(self, filename):
        """ADDED: Attempt to repair corrupted memory file"""
        try:
            # Try to restore from backup first
            if self._restore_from_backup():
                return self.memory
            
            # Try manual repair
            with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read().strip()
            
            # Basic JSON repair attempts
            if content and not content.endswith('}'):
                content += '}'
            if content and not content.startswith('{'):
                content = '{' + content
            
            repaired_data = json.loads(content)
            print("[SUCCESS] Successfully repaired corrupted memory file")
            
            # Save the repaired version
            self._create_backup()
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(repaired_data, f, indent=2, ensure_ascii=False)
            
            return repaired_data
            
        except Exception as e:
            print(f"[ERROR] Repair failed: {e}")
            return self._create_empty_memory()
    
    def _emergency_recovery(self):
        """ADDED: Emergency recovery when all loading fails"""
        print("[ALERT] Emergency memory recovery...")
        
        # Try backup restoration
        if self._restore_from_backup():
            return
        
        # Create fresh memory system
        print("[NOTE] Creating fresh memory system...")
        self.memory = self._create_empty_memory()
        self.summaries = {"daily_summaries": [], "topic_summaries": {}, "relationship_milestones": []}
        self.analytics = self._create_empty_analytics()
        
        # Save immediately
        self.save_memory()
        print("[SUCCESS] Emergency recovery complete")
    
    def _restore_from_backup(self):
        """ADDED: Restore from most recent backup"""
        try:
            backup_files = [f for f in os.listdir(self.backup_dir) if f.endswith('.backup')]
            if not backup_files:
                return False
            
            latest_backup = os.path.join(self.backup_dir, sorted(backup_files, reverse=True)[0])
            with open(latest_backup, 'r', encoding='utf-8') as f:
                self.memory = json.load(f)
            
            print(f"[SUCCESS] Restored from backup: {os.path.basename(latest_backup)}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Backup restoration failed: {e}")
            return False
    
    def _create_backup(self):
        """ADDED: Create timestamped backup"""
        if not os.path.exists(self.memory_file):
            return
        
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = os.path.join(self.backup_dir, f"joc_memory_{timestamp}.backup")
            shutil.copy2(self.memory_file, backup_filename)
            
            # Keep only last 5 backups
            backup_files = [f for f in os.listdir(self.backup_dir) if f.endswith('.backup')]
            backup_files.sort(reverse=True)
            for old_backup in backup_files[5:]:
                os.remove(os.path.join(self.backup_dir, old_backup))
                
        except Exception as e:
            print(f"[WARNING] Backup creation failed: {e}")

    def _create_empty_memory(self):
        """PRESERVED: Create comprehensive memory structure - ALL FEATURES"""
        return {
            "personal_facts": {},
            "preferences": {},
            "conversation_history": [],
            "search_history": [],
            "shared_experiences": [],
            "inside_jokes": [],
            "relationship_notes": [],
            "emotional_states": [],
            "topics_discussed": {},
            "user_patterns": {},
            "important_moments": [],
            "goals_and_aspirations": [],
            "relationship_progression": [],
            "context_triggers": {},
            "last_conversation": None,
            "memory_version": "3.0_patched"
        }
    
    def _create_empty_analytics(self):
        """PRESERVED: Create analytics tracking structure - ALL FEATURES"""
        return {
            "conversation_stats": {
                "total_conversations": 0,
                "average_length": 0,
                "most_active_days": {},
                "conversation_frequency": {}
            },
            "topic_analytics": {},
            "emotional_analytics": {
                "mood_patterns": {},
                "emotional_triggers": {},
                "positive_moments": [],
                "support_needed_moments": []
            },
            "learning_insights": {
                "personality_traits_discovered": [],
                "relationship_evolution": [],
                "recurring_themes": []
            },
            "memory_health": {
                "last_consolidation": None,
                "memory_size": 0,
                "redundancy_level": 0
            },
            "session_analytics": {
                "average_session_length": 0,
                "cost_efficiency_trends": [],
                "optimal_restart_points": []
            }
        }
    
    def save_memory(self):
        """FIXED: Save enhanced memory with atomic writes and backup - ALL FEATURES"""
        try:
            # Create backup before saving
            self._create_backup()
            
            # Update memory health stats
            self.analytics["memory_health"]["memory_size"] = len(str(self.memory))
            
            # Atomic save - write to temp files first, then rename
            temp_memory = self.memory_file + ".tmp"
            temp_summaries = self.summaries_file + ".tmp"
            temp_analytics = self.analytics_file + ".tmp"
            
            try:
                # Save main memory
                with open(temp_memory, "w", encoding='utf-8') as f:
                    json.dump(self.memory, f, indent=2, ensure_ascii=False)
                
                # Save summaries
                with open(temp_summaries, "w", encoding='utf-8') as f:
                    json.dump(self.summaries, f, indent=2, ensure_ascii=False)
                
                # Save analytics
                with open(temp_analytics, "w", encoding='utf-8') as f:
                    json.dump(self.analytics, f, indent=2, ensure_ascii=False)
                
                # Atomic rename (all or nothing)
                shutil.move(temp_memory, self.memory_file)
                shutil.move(temp_summaries, self.summaries_file)
                shutil.move(temp_analytics, self.analytics_file)
                
                print("[SAVE] Advanced memory saved successfully!")
                
            except Exception as e:
                # Cleanup temp files on failure
                for temp_file in [temp_memory, temp_summaries, temp_analytics]:
                    if os.path.exists(temp_file):
                        try:
                            os.remove(temp_file)
                        except:
                            pass
                raise e
                
        except Exception as e:
            print(f"[ERROR] Memory save failed: {e}")
            if hasattr(self, 'analytics') and "memory_health" in self.analytics:
                self.analytics["memory_health"]["error_count"] = self.analytics["memory_health"].get("error_count", 0) + 1

    def add_conversation(self, user_msg, joc_response):
        """PRESERVED: Enhanced conversation tracking with sentiment and topic analysis - ALL FEATURES"""
        timestamp = datetime.datetime.now().isoformat()
        
        # Clean unicode characters from messages to prevent encoding issues
        clean_user_msg = user_msg.encode('ascii', 'ignore').decode('ascii')
        clean_joc_response = joc_response.encode('ascii', 'ignore').decode('ascii')
        
        # Basic conversation storage
        conversation_entry = {
            "timestamp": timestamp,
            "user": clean_user_msg,
            "joc": clean_joc_response,
            "length": len(clean_user_msg) + len(clean_joc_response),
            "topics": self._extract_topics(clean_user_msg),
            "sentiment": self._analyze_sentiment(clean_user_msg),
            "session_id": self.session_start
        }
        
        self.memory.setdefault("conversation_history", []).append(conversation_entry)
        
        # Update analytics
        self.conversation_count += 1
        self._update_conversation_analytics(conversation_entry)
        
        # Trigger sophisticated learning
        self._advanced_learning_analysis(user_msg, joc_response)
        
        # Auto-consolidate memory if needed
        if len(self.memory["conversation_history"]) > 100:
            self._consolidate_memory()
        
        self.memory["last_conversation"] = timestamp
        self.save_memory()
    
    def _extract_topics(self, text):
        """PRESERVED: Extract topics from conversation using keyword analysis - ALL FEATURES"""
        topic_keywords = {
            "work": ["job", "work", "career", "boss", "office", "meeting", "project"],
            "family": ["family", "parent", "mother", "father", "sibling", "child", "kids", "dad", "daughter"],
            "relationships": ["friend", "girlfriend", "boyfriend", "partner", "relationship", "dating"],
            "hobbies": ["hobby", "game", "music", "art", "sport", "reading", "movie","Japanese","japanese","Japan","japan","anime","Anime","manga","Manga","vtuber","Vtuber","Vtubers","vtubers","Kpop","kpop","k-pop","K-pop","kpop idols","Kpop idols","k-pop idols","K-pop idols","gacha game","gacha games","gacha","gachas","gacha game","gacha games","gacha","gachas","Neuro","Neuro-sama","neuro","neuro-sama"],
            "technology": ["computer", "phone", "app", "software", "coding", "ai", "tech", "Vtuber","vtuber","Vtubers","vtubers","Japan","japan","Japanese","japanese","streaming","Twitch.tv","Neuro","Neuro-sama","neuro","neuro-sama"],
            "health": ["health", "doctor", "exercise", "gym", "sick", "medicine", "wellness"],
            "food": ["food", "restaurant", "cooking", "recipe", "dinner", "lunch", "breakfast"],
            "travel": ["travel", "vacation", "trip", "visit", "country", "city", "hotel","Japan","japan","Japanese","japanese"],
            "education": ["school", "college", "study", "learn", "course", "teacher", "student"],
            "emotions": ["happy", "sad", "angry", "excited", "worried", "stressed", "calm"],
            "meta": ["jo-c", "ai", "conversation", "memory", "remember", "cost", "messages","Neuro","Neuro-sama","neuro","neuro-sama",]
        }
        
        text_lower = text.lower()
        found_topics = []
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                found_topics.append(topic)
        
        return found_topics
    
    def _analyze_sentiment(self, text):
        """PRESERVED: Enhanced sentiment analysis - ALL FEATURES"""
        positive_words = ["happy", "good", "great", "awesome", "love", "excellent", "amazing", "wonderful", "fantastic", "perfect", "excited", "grateful", "thank"]
        negative_words = ["sad", "bad", "terrible", "hate", "awful", "horrible", "annoying", "frustrated", "angry", "upset", "worried", "stressed", "disappointed"]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"
    
    def _update_conversation_analytics(self, conversation):
        """PRESERVED: Update conversation analytics - ALL FEATURES"""
        # Update conversation stats
        stats = self.analytics["conversation_stats"]
        stats["total_conversations"] = stats.get("total_conversations", 0) + 1
        
        # Track topics
        for topic in conversation["topics"]:
            if topic not in self.analytics["topic_analytics"]:
                self.analytics["topic_analytics"][topic] = {"count": 0, "last_discussed": None, "contexts": []}
            self.analytics["topic_analytics"][topic]["count"] += 1
            self.analytics["topic_analytics"][topic]["last_discussed"] = conversation["timestamp"]
        
        # Track emotional patterns
        sentiment = conversation["sentiment"]
        if sentiment not in self.analytics["emotional_analytics"]["mood_patterns"]:
            self.analytics["emotional_analytics"]["mood_patterns"][sentiment] = 0
        self.analytics["emotional_analytics"]["mood_patterns"][sentiment] += 1
    
    def _advanced_learning_analysis(self, user_msg, joc_response):
        """PRESERVED: Sophisticated learning from conversation patterns - ALL FEATURES"""
        user_lower = user_msg.lower()
        
        # Enhanced personal fact detection
        self._extract_personal_facts(user_msg)
        
        # Emotional state tracking
        self._track_emotional_state(user_msg, joc_response)
        
        # Goal and aspiration detection
        self._detect_goals(user_msg)
        
        # Relationship progression tracking
        self._track_relationship_progression(user_msg, joc_response)
        
        # Pattern recognition
        self._analyze_communication_patterns(user_msg)
        
        # Context trigger detection
        self._detect_context_triggers(user_msg, joc_response)
    
    def _extract_personal_facts(self, text):
        """PRESERVED: Enhanced personal fact extraction with multiple patterns - ALL FEATURES"""
        patterns = [
            (r"my name is (\w+)", "name"),
            (r"i am (\d+) years old", "age"),
            (r"i work as a (.+?)(?:\.|,|$)", "job"),
            (r"i live in ([\w\s]+?)(?:\.|,|$)", "location"),
            (r"i study (\w+)", "education"),
            (r"i'm from ([\w\s]+?)(?:\.|,|$)", "origin"),
            (r"i have a (.+?)(?:\.|,|$)", "possession"),
            (r"i like (.+?)(?:\.|,|$)", "preference_like"),
            (r"i love (.+?)(?:\.|,|$)", "preference_love"),
            (r"i prefer (.+?)(?:\.|,|$)", "preference_prefer"),
            (r"i enjoy (.+?)(?:\.|,|$)", "preference_enjoy"),
            (r"i hate (.+?)(?:\.|,|$)", "preference_dislike"),
            (r"i don't like (.+?)(?:\.|,|$)", "preference_dislike"),
            (r"i dislike (.+?)(?:\.|,|$)", "preference_dislike"),
            (r"i'm feeling (\w+)", "current_mood"),
            (r"i feel (\w+)", "current_mood"),
            (r"i'm (stressed|tired|excited|nervous|anxious|happy|sad|overwhelmed|confident)", "emotional_state"),
            (r"i'm worried about (.+?)(?:\.|,|$)", "concern"),
            (r"i'm excited about (.+?)(?:\.|,|$)", "excitement"),
            (r"my (mom|mother|dad|father|sister|brother|wife|husband|girlfriend|boyfriend|partner) (.+?)(?:\.|,|$)", "family_info"),
            (r"my (dog|cat|pet) is named (.+?)(?:\.|,|$)", "pet_name"),
            (r"my (dog|cat|pet) (.+?)(?:\.|,|$)", "pet_info"),
            (r"my best friend (.+?)(?:\.|,|$)", "friend_info"),
            (r"my (kids|children|son|daughter) (.+?)(?:\.|,|$)", "family_info"),
            (r"i want to (.+?)(?:\.|,|$)", "goal"),
            (r"i'm trying to (.+?)(?:\.|,|$)", "goal"),
            (r"my goal is to (.+?)(?:\.|,|$)", "goal"),
            (r"i hope to (.+?)(?:\.|,|$)", "aspiration"),
            (r"i plan to (.+?)(?:\.|,|$)", "plan"),
            (r"i'm working on (.+?)(?:\.|,|$)", "current_project"),
            (r"i'm sick", "health_status"),
            (r"i hurt my (.+?)(?:\.|,|$)", "injury"),
            (r"i have a (.+?) appointment", "medical_appointment"),
            (r"i'm taking (.+?) medication", "medication"),
            (r"i'm feeling better", "health_status"),
            (r"i have (.+?) pain", "health_issue"),
            (r"i can (.+?)(?:\.|,|$)", "skill"),
            (r"i'm good at (.+?)(?:\.|,|$)", "strength"),
            (r"i'm terrible at (.+?)(?:\.|,|$)", "weakness"),
            (r"i know how to (.+?)(?:\.|,|$)", "skill"),
            (r"i'm learning (.+?)(?:\.|,|$)", "learning"),
            (r"i'm starting (.+?)(?:\.|,|$)", "new_activity"),
            (r"i just finished (.+?)(?:\.|,|$)", "completed_activity"),
            (r"next week i (.+?)(?:\.|,|$)", "upcoming_event"),
            (r"tomorrow i (.+?)(?:\.|,|$)", "upcoming_event"),
            (r"i usually (.+?)(?:\.|,|$)", "routine"),
            (r"i always (.+?)(?:\.|,|$)", "habit"),
            (r"i never (.+?)(?:\.|,|$)", "avoid"),
            (r"every day i (.+?)(?:\.|,|$)", "daily_routine"),
            (r"i tend to (.+?)(?:\.|,|$)", "tendency"),
            (r"i'm afraid of (.+?)(?:\.|,|$)", "fear"),
            (r"i hate when (.+?)(?:\.|,|$)", "pet_peeve"),
            (r"i'm struggling with (.+?)(?:\.|,|$)", "challenge"),
            (r"i can't stand (.+?)(?:\.|,|$)", "strong_dislike"),
            (r"i just (.+?)(?:\.|,|$)", "recent_achievement"),
            (r"i finally (.+?)(?:\.|,|$)", "accomplishment"),
            (r"i graduated from (.+?)(?:\.|,|$)", "education_completed"),
            (r"i used to (.+?)(?:\.|,|$)", "past_experience"),
            (r"when i was younger (.+?)(?:\.|,|$)", "childhood"),
            (r"i believe (.+?)(?:\.|,|$)", "belief"),
            (r"it's important to me (.+?)(?:\.|,|$)", "value"),
            (r"i care about (.+?)(?:\.|,|$)", "value"),
            (r"i collect (.+?)(?:\.|,|$)", "hobby_collection"),
            (r"i play (.+?)(?:\.|,|$)", "activity"),
            (r"i watch (.+?)(?:\.|,|$)", "entertainment"),
            (r"i listen to (.+?)(?:\.|,|$)", "music_preference"),
            (r"i read (.+?)(?:\.|,|$)", "reading_preference"),
        ]
        
        text_lower = text.lower()
        for pattern, fact_type in patterns:
            match = re.search(pattern, text_lower)
            if match:
                value = match.group(1).strip()
                if len(value) > 0 and len(value) < 100:
                    if fact_type.startswith("preference_"):
                        preference_type = fact_type.replace("preference_", "")
                        fact_key = f"{preference_type}_{value.replace(' ', '_')[:20]}"
                        fact_value = f"{preference_type} {value}"
                        self.add_personal_fact(fact_key, fact_value)
                    else:
                        self.add_personal_fact(fact_type, value)
    
    def _track_emotional_state(self, user_msg, joc_response):
        """PRESERVED: Track emotional moments and states - ALL FEATURES"""
        emotional_indicators = {
            "excitement": ["excited", "amazing", "awesome", "fantastic", "incredible", "thrilled"],
            "happiness": ["happy", "glad", "joyful", "cheerful", "delighted", "pleased"],
            "sadness": ["sad", "depressed", "down", "upset", "disappointed", "heartbroken"],
            "anxiety": ["worried", "anxious", "nervous", "stressed", "concerned", "overwhelmed"],
            "anger": ["angry", "mad", "frustrated", "annoyed", "furious", "irritated"],
            "gratitude": ["thank", "grateful", "appreciate", "thankful", "blessed"],
            "confusion": ["confused", "lost", "don't understand", "unclear", "puzzled"],
            "confidence": ["confident", "sure", "certain", "determined", "ready"]
        }
        
        user_lower = user_msg.lower()
        detected_emotions = []
        
        for emotion, indicators in emotional_indicators.items():
            if any(indicator in user_lower for indicator in indicators):
                detected_emotions.append(emotion)
        
        if detected_emotions:
            emotional_entry = {
                "timestamp": datetime.datetime.now().isoformat(),
                "emotions": detected_emotions,
                "context": user_msg[:100] + "..." if len(user_msg) > 100 else user_msg,
                "joc_response_type": self._categorize_response(joc_response),
                "intensity": self._calculate_emotional_intensity(user_msg)
            }
            self.memory.setdefault("emotional_states", []).append(emotional_entry)
            
            # Keep only recent emotional states
            if len(self.memory["emotional_states"]) > 50:
                self.memory["emotional_states"] = self.memory["emotional_states"][-50:]
    
    def _categorize_response(self, response):
        '''PRESERVED: Categorize Jo-C's response type - ALL FEATURES'''
        response_lower = response.lower()
        
        if any(word in response_lower for word in ["*rolls eyes*", "*smirks*", "sarcastic"]):
            return "sarcastic"
        elif any(word in response_lower for word in ["understand", "here for you", "support", "sorry to hear"]):
            return "supportive"
        elif any(word in response_lower for word in ["*laughs*", "*chuckles*", "funny", "hilarious"]):
            return "humorous"
        elif any(word in response_lower for word in ["think", "analyze", "consider", "logical"]):
            return "analytical"
        elif any(word in response_lower for word in ["*runs hand through hair*", "*sighs*", "*thinking*"]):
            return "expressive"
        else:
            return "conversational"
    
    def _calculate_emotional_intensity(self, text):
        """PRESERVED: Calculate emotional intensity of message - ALL FEATURES"""
        intensity_indicators = {
            "high": ["!", "very", "extremely", "absolutely", "totally", "completely", "really really"],
            "medium": ["quite", "pretty", "fairly", "somewhat", "rather"],
            "low": ["a bit", "slightly", "kind of", "sort of", "maybe"]
        }
        
        text_lower = text.lower()
        exclamation_count = text.count("!")
        caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
        
        # Base intensity on indicators and formatting
        if exclamation_count >= 2 or caps_ratio > 0.3:
            return "high"
        elif any(indicator in text_lower for indicator in intensity_indicators["high"]):
            return "high"
        elif any(indicator in text_lower for indicator in intensity_indicators["medium"]):
            return "medium"
        elif any(indicator in text_lower for indicator in intensity_indicators["low"]):
            return "low"
        else:
            return "medium"
    
    def _detect_goals(self, text):
        """PRESERVED: Detect user goals and aspirations - ALL FEATURES"""
        goal_patterns = [
            r"i want to (.+?)(?:\.|,|$)",
            r"i hope to (.+?)(?:\.|,|$)",
            r"my goal is to (.+?)(?:\.|,|$)",
            r"i'm planning to (.+?)(?:\.|,|$)",
            r"i'm trying to (.+?)(?:\.|,|$)",
            r"i need to (.+?)(?:\.|,|$)",
            r"i should (.+?)(?:\.|,|$)"
        ]
        
        text_lower = text.lower()
        for pattern in goal_patterns:
            match = re.search(pattern, text_lower)
            if match:
                goal = match.group(1).strip()
                if len(goal) > 3 and len(goal) < 200:  # Reasonable goal length
                    goal_entry = {
                        "goal": goal,
                        "timestamp": datetime.datetime.now().isoformat(),
                        "category": self._categorize_goal(goal),
                        "mentioned_count": 1,
                        "confidence": self._calculate_goal_confidence(text, goal)
                    }
                    
                    # Check if similar goal already exists
                    existing = False
                    for existing_goal in self.memory.setdefault("goals_and_aspirations", []):
                        if self._goals_similar(goal.lower(), existing_goal["goal"].lower()):
                            existing_goal["mentioned_count"] += 1
                            existing_goal["last_mentioned"] = datetime.datetime.now().isoformat()
                            existing = True
                            break
                    
                    if not existing:
                        self.memory["goals_and_aspirations"].append(goal_entry)
    
    def _goals_similar(self, goal1, goal2):
        """PRESERVED: Check if two goals are similar - ALL FEATURES"""
        # Simple similarity check
        words1 = set(goal1.split())
        words2 = set(goal2.split())
        overlap = len(words1.intersection(words2))
        total_unique = len(words1.union(words2))
        similarity = overlap / total_unique if total_unique > 0 else 0
        return similarity > 0.6
    
    def _categorize_goal(self, goal):
        """PRESERVED: Categorize detected goals - ALL FEATURES"""
        goal_lower = goal.lower()
        
        categories = {
            "career": ["job", "career", "work", "promotion", "business", "professional"],
            "learning": ["learn", "study", "skill", "course", "education", "knowledge"],
            "health": ["health", "fitness", "exercise", "gym", "diet", "weight"],
            "travel": ["travel", "visit", "trip", "vacation", "explore", "country"],
            "relationships": ["relationship", "dating", "friend", "family", "social"],
            "creative": ["write", "art", "music", "create", "design", "build"],
            "financial": ["money", "save", "buy", "invest", "budget", "financial"],
            "personal": ["improve", "better", "change", "habit", "lifestyle"]
        }
        
        for category, keywords in categories.items():
            if any(keyword in goal_lower for keyword in keywords):
                return category
        
        return "general"
    
    def _calculate_goal_confidence(self, text, goal):
        """PRESERVED: Calculate confidence level of goal detection - ALL FEATURES"""
        confidence_indicators = {
            "high": ["definitely", "absolutely", "determined", "committed", "will"],
            "medium": ["want", "hope", "plan", "trying", "should"],
            "low": ["maybe", "might", "consider", "think about", "possibly"]
        }
        
        text_lower = text.lower()
        
        for level, indicators in confidence_indicators.items():
            if any(indicator in text_lower for indicator in indicators):
                return level
        
        return "medium"
    
    def _track_relationship_progression(self, user_msg, joc_response):
        """PRESERVED: Track the evolution of the relationship with Jo-C - ALL FEATURES"""
        relationship_indicators = {
            "trust_building": ["personal", "secret", "private", "tell you something", "confide"],
            "comfort_increase": ["comfortable", "easy to talk", "understand me", "feel safe"],
            "humor_appreciation": ["funny", "made me laugh", "hilarious", "witty", "clever"],
            "emotional_support": ["help me", "support", "there for me", "understand", "comfort"],
            "friendship_deepening": ["friend", "care about", "important to me", "like you", "appreciate you"],
            "appreciation": ["thank you", "grateful", "appreciate", "helpful", "amazing"],
            "playful_interaction": ["tease", "joke", "play", "fun", "silly", "sarcastic"],
            "intellectual_connection": ["smart", "intelligent", "insightful", "wise", "clever"]
        }
        
        user_lower = user_msg.lower()
        
        for indicator_type, phrases in relationship_indicators.items():
            if any(phrase in user_lower for phrase in phrases):
                milestone = {
                    "type": indicator_type,
                    "timestamp": datetime.datetime.now().isoformat(),
                    "context": user_msg[:100] + "..." if len(user_msg) > 100 else user_msg,
                    "significance": self._calculate_significance(indicator_type),
                    "joc_response_summary": joc_response[:50] + "..." if len(joc_response) > 50 else joc_response
                }
                self.memory.setdefault("relationship_progression", []).append(milestone)
                
                # Keep only significant milestones
                if len(self.memory["relationship_progression"]) > 30:
                    # Sort by significance and keep top milestones
                    self.memory["relationship_progression"].sort(key=lambda x: x["significance"], reverse=True)
                    self.memory["relationship_progression"] = self.memory["relationship_progression"][:25]
    
    def _calculate_significance(self, indicator_type):
        """PRESERVED: Calculate significance score for relationship milestones - ALL FEATURES"""
        significance_scores = {
            "trust_building": 9,
            "emotional_support": 8,
            "friendship_deepening": 8,
            "intellectual_connection": 7,
            "comfort_increase": 6,
            "appreciation": 5,
            "humor_appreciation": 4,
            "playful_interaction": 3
        }
        return significance_scores.get(indicator_type, 2)
    
    def _analyze_communication_patterns(self, text):
        """PRESERVED: Analyze user's communication patterns - ALL FEATURES"""
        patterns = self.memory.setdefault("user_patterns", {})
        
        # Message length pattern
        length = len(text)
        if "message_lengths" not in patterns:
            patterns["message_lengths"] = []
        patterns["message_lengths"].append(length)
        
        # Keep only recent patterns
        if len(patterns["message_lengths"]) > 50:
            patterns["message_lengths"] = patterns["message_lengths"][-50:]
        
        # Communication style analysis
        text_lower = text.lower()
        
        # Question frequency
        question_count = text.count("?")
        patterns["average_questions"] = patterns.get("average_questions", 0) * 0.9 + question_count * 0.1
        
        # Formality level analysis
        formal_indicators = ["please", "thank you", "could you", "would you", "excuse me"]
        informal_indicators = ["hey", "yeah", "gonna", "wanna", "lol", "haha", "nah"]
        
        formal_score = sum(1 for indicator in formal_indicators if indicator in text_lower)
        informal_score = sum(1 for indicator in informal_indicators if indicator in text_lower)
        
        if "formality_trend" not in patterns:
            patterns["formality_trend"] = []
        
        if formal_score > informal_score:
            patterns["formality_trend"].append("formal")
        elif informal_score > formal_score:
            patterns["formality_trend"].append("informal")
        else:
            patterns["formality_trend"].append("neutral")
        
        # Keep only recent trend data
        if len(patterns["formality_trend"]) > 30:
            patterns["formality_trend"] = patterns["formality_trend"][-30:]
        
        # Vocabulary complexity analysis
        word_count = len(text.split())
        avg_word_length = sum(len(word) for word in text.split()) / word_count if word_count > 0 else 0
        
        if "vocabulary_complexity" not in patterns:
            patterns["vocabulary_complexity"] = []
        patterns["vocabulary_complexity"].append(avg_word_length)
        
        if len(patterns["vocabulary_complexity"]) > 20:
            patterns["vocabulary_complexity"] = patterns["vocabulary_complexity"][-20:]
    
    def _detect_context_triggers(self, user_msg, joc_response):
        """PRESERVED: Detect important context triggers for future reference - ALL FEATURES"""
        user_lower = user_msg.lower()
        
        # Memory request triggers
        memory_triggers = ["remember", "don't forget", "keep in mind", "important", "note that"]
        
        for trigger in memory_triggers:
            if trigger in user_lower:
                trigger_context = user_msg.replace(trigger, '').strip()
                if len(trigger_context) > 5:
                    memory_trigger_entry = {
                        "trigger": trigger_context,
                        "full_context": user_msg,
                        "timestamp": datetime.datetime.now().isoformat(),
                        "priority": "user_requested",
                        "category": self._categorize_trigger_context(trigger_context)
                    }
                    self.memory.setdefault("context_triggers", {}).setdefault("user_requested", []).append(memory_trigger_entry)
        
        # Preference triggers
        preference_triggers = ["i love", "i hate", "i prefer", "i like", "i dislike"]
        
        for trigger in preference_triggers:
            if trigger in user_lower:
                preference_context = user_msg.replace(trigger, '').strip()
                if len(preference_context) > 3:
                    self.add_preference("detected", f"{trigger} {preference_context}")
    
    def _categorize_trigger_context(self, context):
        """PRESERVED: Categorize context triggers - ALL FEATURES"""
        context_lower = context.lower()
        
        categories = {
            "personal": ["my", "i am", "i have", "my family", "personal"],
            "preferences": ["like", "love", "hate", "prefer", "enjoy"],
            "goals": ["want", "hope", "plan", "goal", "achieve"],
            "facts": ["fact", "information", "detail", "data"],
            "experiences": ["experience", "happened", "did", "went", "saw"]
        }
        
        for category, keywords in categories.items():
            if any(keyword in context_lower for keyword in keywords):
                return category
        
        return "general"
    
    def _consolidate_memory(self):
        """PRESERVED: Consolidate and optimize memory storage - ALL FEATURES"""
        print("[MEMORY] Consolidating advanced memory system...")
        
        # Archive older conversations but keep summaries
        if len(self.memory["conversation_history"]) > 100:
            # Keep only recent conversations
            archived_conversations = self.memory["conversation_history"][:-75]
            self.memory["conversation_history"] = self.memory["conversation_history"][-75:]
            
            # Create summary of archived conversations
            self._create_conversation_summary(archived_conversations)
        
        # Consolidate emotional states
        if len(self.memory.get("emotional_states", [])) > 50:
            self.memory["emotional_states"] = self.memory["emotional_states"][-40:]
        
        # Update consolidation timestamp
        self.analytics["memory_health"]["last_consolidation"] = datetime.datetime.now().isoformat()
        
        print("[SUCCESS] Advanced memory consolidation complete")
    
    def _create_conversation_summary(self, conversations):
        """PRESERVED: Create summary of archived conversations - ALL FEATURES"""
        if not conversations:
            return
        
        # Extract key themes and topics
        all_topics = []
        sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
        
        for conv in conversations:
            all_topics.extend(conv.get("topics", []))
            sentiment = conv.get("sentiment", "neutral")
            sentiment_counts[sentiment] += 1
        
        # Count topic frequency
        topic_frequency = {}
        for topic in all_topics:
            topic_frequency[topic] = topic_frequency.get(topic, 0) + 1
        
        # Create summary
        summary = {
            "period": f"{conversations[0]['timestamp']} to {conversations[-1]['timestamp']}",
            "conversation_count": len(conversations),
            "main_topics": sorted(topic_frequency.items(), key=lambda x: x[1], reverse=True)[:5],
            "overall_sentiment": max(sentiment_counts, key=sentiment_counts.get),
            "timestamp": datetime.datetime.now().isoformat()
        }
        
        self.summaries["daily_summaries"].append(summary)
        
        # Keep only recent summaries
        if len(self.summaries["daily_summaries"]) > 30:
            self.summaries["daily_summaries"] = self.summaries["daily_summaries"][-25:]
    
    def get_smart_memory_context(self, current_topic=None, emotional_context=None):
        """COMPLETE: Get contextually relevant memory for current conversation - ALL FEATURES RESTORED"""
        context = "\n=== JO-C'S ENHANCED MEMORY SYSTEM ===\n"
        
        try:
            # Relationship status with progression analysis
            context += self._get_relationship_status()
            
            # Prioritized personal facts
            context += self._get_prioritized_personal_facts()
            
            # Contextually relevant experiences
            if current_topic:
                context += self._get_topic_relevant_memories(current_topic)
            
            # Recent conversation insights with sentiment analysis
            context += self._get_conversation_insights()
            
            # User patterns and communication style
            context += self._get_relevant_patterns()
            
            # Recent emotional context
            if emotional_context and emotional_context != "neutral":
                context += self._get_emotional_context(emotional_context)
            
            # Goals and aspirations relevant to current context
            context += self._get_relevant_goals(current_topic)
            
        except Exception as e:
            context += f"Memory access error: {str(e)}\n"
        
        context += "\n=== END ENHANCED MEMORY SYSTEM ===\n"
        return context
    
    def get_contextual_memory(self, user_message):
        """Smart memory loading based on message complexity and relevance - ENHANCED"""
        if not user_message:
            return self.get_minimal_memory_context()
        
        # Analyze message to determine memory needs
        message_lower = user_message.lower()
        word_count = len(user_message.split())
        
        # Simple/short messages get minimal context
        if word_count <= 5 and not self._needs_memory_context(message_lower):
            return self.get_minimal_memory_context()
        
        # Memory-specific queries get enhanced contextual recall
        if self._is_memory_query(message_lower):
            enhanced_context = self.get_contextual_recall(user_message)
            base_context = self.get_smart_memory_context()
            if enhanced_context:
                return f"{base_context}\n\n=== RELEVANT MEMORIES ===\n{enhanced_context}"
            return base_context
        
        # Topic-specific messages get enhanced targeted context
        topic = self._extract_topic_from_message(message_lower)
        if topic:
            enhanced_context = self.get_contextual_recall(user_message)
            base_context = self.get_targeted_memory_context(topic)
            if enhanced_context:
                return f"{base_context}\n\n=== RELEVANT MEMORIES ===\n{enhanced_context}"
            return base_context
        
        # Default: Use enhanced contextual recall for all complex messages
        enhanced_context = self.get_contextual_recall(user_message)
        base_context = self.get_smart_memory_context()
        if enhanced_context:
            return f"{base_context}\n\n=== RELEVANT MEMORIES ===\n{enhanced_context}"
        return base_context
    
    def get_minimal_memory_context(self):
        """Minimal memory context for simple responses"""
        context = "\n=== JO-C'S MEMORY (MINIMAL) ===\n"
        try:
            # Relationship status and essential identity facts
            context += self._get_relationship_status()
            context += self._get_essential_identity_facts()
        except Exception as e:
            context += f"Memory access error: {str(e)}\n"
        context += "=== END MEMORY ===\n"
        return context
    
    def _get_essential_identity_facts(self):
        """Get core identity facts needed for basic recognition"""
        facts = self.memory.get("personal_facts", {})
        if not facts:
            return ""
        
        # Only include the most essential identity facts
        essential_keys = ["name", "occupation", "location"]
        context = "Essential Facts:\n"
        
        for key in essential_keys:
            if key in facts:
                fact_data = facts[key]
                value = fact_data.get("value", "") if isinstance(fact_data, dict) else fact_data
                if value:
                    context += f"- {key.title()}: {value}\n"
        
        return context + "\n"
    
    def get_targeted_memory_context(self, topic):
        """Targeted memory context for specific topics"""
        context = "\n=== JO-C'S MEMORY (TARGETED) ===\n"
        try:
            # Always include relationship status
            context += self._get_relationship_status()
            
            # Add topic-relevant facts only
            context += self._get_topic_relevant_facts(topic)
            
            # Add recent conversations if relevant to topic
            context += self._get_topic_relevant_memories(topic)
            
        except Exception as e:
            context += f"Memory access error: {str(e)}\n"
        context += "=== END MEMORY ===\n"
        return context
    
    def _needs_memory_context(self, message_lower):
        """Check if simple message needs memory context"""
        memory_triggers = [
            'remember', 'recall', 'memory', 'tell me about', 'what about',
            'you mentioned', 'earlier', 'before', 'last time', 'previously'
        ]
        return any(trigger in message_lower for trigger in memory_triggers)
    
    def _is_memory_query(self, message_lower):
        """Check if message is specifically asking about memory/history"""
        memory_queries = [
            'what do you remember', 'tell me about', 'what about my',
            'do you remember when', 'recall', 'memory system',
            'what do you know about', 'tell me what you know'
        ]
        return any(query in message_lower for query in memory_queries)
    
    def _extract_topic_from_message(self, message_lower):
        """Extract topic from message for targeted memory loading"""
        # Music-related topics
        if any(word in message_lower for word in ['music', 'song', 'kpop', 'band', 'artist', 'album']):
            return 'music'
        
        # Food-related topics  
        if any(word in message_lower for word in ['food', 'eat', 'pizza', 'restaurant', 'cooking']):
            return 'food'
        
        # Gaming-related topics
        if any(word in message_lower for word in ['game', 'gaming', 'play', 'stream', 'streaming']):
            return 'gaming'
        
        # Family-related topics
        if any(word in message_lower for word in ['family', 'sister', 'brother', 'mom', 'mother']):
            return 'family'
        
        return None
    
    def _get_topic_relevant_facts(self, topic):
        """Get personal facts relevant to specific topic"""
        facts = self.memory.get("personal_facts", {})
        if not facts:
            return ""
        
        relevant_facts = {}
        
        # Filter facts by topic
        for key, data in facts.items():
            key_lower = key.lower()
            value = data.get("value", "") if isinstance(data, dict) else data
            value_lower = str(value).lower()
            
            # Topic-specific filtering
            if topic == 'music' and any(word in key_lower + value_lower for word in ['music', 'song', 'kpop', 'band', 'artist']):
                relevant_facts[key] = value
            elif topic == 'food' and any(word in key_lower + value_lower for word in ['food', 'pizza', 'eat', 'restaurant']):
                relevant_facts[key] = value
            elif topic == 'gaming' and any(word in key_lower + value_lower for word in ['game', 'gaming', 'stream']):
                relevant_facts[key] = value
            elif topic == 'family' and any(word in key_lower + value_lower for word in ['family', 'sister', 'brother', 'mom']):
                relevant_facts[key] = value
        
        if not relevant_facts:
            return ""
        
        context = f"Relevant Facts ({topic.title()}):\n"
        for key, value in relevant_facts.items():
            context += f"- {key.title()}: {value}\n"
        
        return context + "\n"
    
    def _get_relationship_status(self):
        """COMPLETE: Get current relationship status and progression - ALL FEATURES RESTORED"""
        progression = self.memory.get("relationship_progression", [])
        if not progression:
            return "Relationship Status: New connection, building rapport\n\n"
        
        # Get recent milestones
        recent_milestones = sorted(progression, key=lambda x: x["timestamp"], reverse=True)[:5]
        status = "Relationship Status: "
        
        milestone_types = [m["type"] for m in recent_milestones]
        
        # Analyze relationship depth
        if "trust_building" in milestone_types and "emotional_support" in milestone_types:
            status += "Deep trust and emotional connection established"
        elif "friendship_deepening" in milestone_types:
            status += "Strong friendship with growing trust"
        elif "trust_building" in milestone_types:
            status += "Building trust and openness"
        elif "comfort_increase" in milestone_types:
            status += "Increasing comfort and familiarity"
        else:
            status += "Developing connection"
        
        # Add recent milestone info
        if recent_milestones:
            status += f" (Recent: {recent_milestones[0]['type']})"
        
        return status + "\n\n"
    
    def _get_prioritized_personal_facts(self):
        """COMPLETE: Get most important personal facts - ALL FEATURES RESTORED"""
        facts = self.memory.get("personal_facts", {})
        if not facts:
            return ""
        
        # Prioritize certain types of facts
        priority_order = [
            "name",
            "age", 
            "gender",
            "location",
            "occupation",
            "interests",
            "hobbies",
            "values",
            "beliefs",
            "goals",
            "preferences",
            "strengths",
            "weaknesses",
            "skills",
            "experiences",
            "emotional_state",
            "current_mood",
            "current_project",
            "health_status",
            "injury",
            "medical_appointment",
            "medication",
            "family_info",
            "friend_info",
            "pet_info",
            "pet_name",
            "goal",
            "aspiration",
            "plan",
            "upcoming_event",
            "completed_activity",
            "learning",
            "new_activity",
            "strength",
            "weakness",
            "skill"
        ]
        
        context = "Key Personal Facts:\n"
        added_facts = set()
        
        # Add priority facts first
        for priority in priority_order:
            if priority in facts and priority not in added_facts:
                fact_data = facts[priority]
                value = fact_data.get("value", "") if isinstance(fact_data, dict) else fact_data
                context += f"- {priority.title()}: {value}\n"
                added_facts.add(priority)
        
        # Add other significant facts
        for key, data in facts.items():
            if key not in added_facts:
                value = data.get("value", "") if isinstance(data, dict) else data
                if len(str(value)) > 0:
                    context += f"- {key.title()}: {value}\n"
                    added_facts.add(key)
                    if len(added_facts) >= 15:  # Reasonable limit
                        break
        
        return context + "\n"   
    def _get_contextual_facts(self, current_topic, user_message):
        """ADDED: Get facts relevant to current conversation context"""
        facts = self.memory.get("personal_facts", {})
        user_lower = user_message.lower() if user_message else ""
        relevant_facts = []
        
        # Health context - when user mentions feeling/health
        if any(word in user_lower for word in ['sick', 'hurt', 'pain', 'doctor', 'tired', 'feeling', 'appointment', 'medication']):
            health_facts = [key for key in facts.keys() if any(health_word in key for health_word in ['health', 'injury', 'medication', 'medical', 'sick'])]
            relevant_facts.extend(health_facts[:3])
            print(f"[HEALTH] Health context detected - recalling: {health_facts[:3]}")
        
        # Family context - when user mentions family/relationships
        if any(word in user_lower for word in ['mom', 'dad', 'mother', 'father', 'family', 'sister', 'brother', 'wife', 'husband', 'girlfriend', 'boyfriend', 'kids', 'children']):
            family_facts = [key for key in facts.keys() if any(family_word in key for family_word in ['family', 'pet', 'friend', 'mom', 'dad', 'sister', 'brother'])]
            relevant_facts.extend(family_facts[:3])
            print(f"[FAMILY] Family context detected - recalling: {family_facts[:3]}")
        
        # Work/goal context - when user mentions projects/goals
        if any(word in user_lower for word in ['work', 'job', 'project', 'goal', 'trying', 'working', 'plan', 'want', 'hope', 'learning']):
            work_facts = [key for key in facts.keys() if any(work_word in key for work_word in ['goal', 'project', 'job', 'work', 'plan', 'aspiration', 'learning'])]
            relevant_facts.extend(work_facts[:3])
            print(f"[WORK] Work/Goal context detected - recalling: {work_facts[:3]}")
        
        # Emotional context - when user expresses feelings
        if any(word in user_lower for word in ['stressed', 'worried', 'excited', 'happy', 'sad', 'nervous', 'anxious', 'afraid', 'struggling']):
            emotional_facts = [key for key in facts.keys() if any(emotion_word in key for emotion_word in ['mood', 'emotional', 'concern', 'excitement', 'fear', 'challenge'])]
            relevant_facts.extend(emotional_facts[:2])
            print(f"[HAPPY] Emotional context detected - recalling: {emotional_facts[:2]}")
        
        # Entertainment context - when user mentions music, movies, shows, etc.
        if any(word in user_lower for word in ['music', 'song', 'band', 'artist', 'album', 'listen', 'playlist']):
            music_facts = [key for key in facts.keys() if any(music_word in key for music_word in ['music_preference', 'listen', 'preference_love', 'preference_like']) and any(music_term in str(facts.get(key, '')) for music_term in ['music', 'song', 'band', 'artist'])]
            relevant_facts.extend(music_facts[:3])
            print(f"[AUDIO] Music context detected - recalling: {music_facts[:3]}")

        # Movie/TV context  
        if any(word in user_lower for word in ['movie', 'film', 'show', 'tv', 'netflix', 'watch', 'series']):
            entertainment_facts = [key for key in facts.keys() if any(ent_word in key for ent_word in ['entertainment', 'watch', 'preference']) and any(ent_term in str(facts.get(key, '')) for ent_term in ['movie', 'show', 'tv', 'netflix', 'film'])]
            relevant_facts.extend(entertainment_facts[:3])
            print(f"[VIDEO] Entertainment context detected - recalling: {entertainment_facts[:3]}")

        # Gaming context
        if any(word in user_lower for word in ['game', 'gaming', 'play', 'xbox', 'playstation', 'pc', 'steam']):
            gaming_facts = [key for key in facts.keys() if any(game_word in key for game_word in ['activity', 'hobby', 'preference']) and any(game_term in str(facts.get(key, '')) for game_term in ['game', 'gaming', 'play', 'xbox', 'playstation'])]
            relevant_facts.extend(gaming_facts[:2])
            print(f"[GAME] Gaming context detected - recalling: {gaming_facts[:2]}")
        
        # Hobby/activity context - when user mentions activities
        if any(word in user_lower for word in ['hobby', 'collect', 'read', 'book']):
            hobby_facts = [key for key in facts.keys() if any(hobby_word in key for hobby_word in ['hobby', 'activity', 'reading', 'preference', 'collect'])]
            relevant_facts.extend(hobby_facts[:2])
            print(f"[TARGET] Hobby context detected - recalling: {hobby_facts[:2]}")
        
        # Remove duplicates and return top contextual facts
        unique_facts = list(dict.fromkeys(relevant_facts))  # Removes duplicates while preserving order
        return unique_facts[:5]  # Return top 5 contextual facts 
    def get_complete_memory_dump(self):
        """Get ALL remembered facts - for 'what do you remember about me' questions"""
        facts = self.memory.get("personal_facts", {})
        
        if not facts:
            return "I don't have any specific facts stored about you yet, but I'm learning!\n\n"
        
        context = "=== EVERYTHING I REMEMBER ABOUT YOU ===\n\n"
        
        # Organize by categories
        categories = {
            "Basic Info": ["name", "age", "job", "location", "education", "origin"],
            "Current Status": ["current_mood", "emotional_state", "health_status", "injury"],
            "Goals & Projects": ["goal", "aspiration", "plan", "current_project", "learning"],
            "Family & Relationships": ["family_info", "pet_name", "pet_info", "friend_info"],
            "Preferences": ["preference_love", "preference_like", "preference_prefer", "preference_enjoy"],
            "Dislikes": ["preference_dislike", "strong_dislike", "pet_peeve", "avoid"],
            "Entertainment": ["music_preference", "entertainment", "reading_preference", "hobby_collection"],
            "Skills & Abilities": ["skill", "strength", "weakness"],
            "Health & Challenges": ["medication", "medical_appointment", "health_issue", "challenge", "fear"],
            "Routines & Habits": ["routine", "habit", "daily_routine", "tendency"],
            "Past & Achievements": ["past_experience", "childhood", "education_completed", "accomplishment"],
            "Values & Beliefs": ["belief", "value"]
        }
        
        for category, fact_types in categories.items():
            category_facts = []
            for fact_type in fact_types:
                if fact_type in facts:
                    fact_data = facts[fact_type]
                    value = fact_data.get("value", "") if isinstance(fact_data, dict) else fact_data
                    if value:
                        category_facts.append(f"• {fact_type.replace('_', ' ').title()}: {value}")
            
            if category_facts:
                context += f"**{category}:**\n"
                context += "\n".join(category_facts)
                context += "\n\n"
        
        # Add any uncategorized facts
        categorized_types = [fact for category_list in categories.values() for fact in category_list]
        uncategorized = []
        for key, data in facts.items():
            if key not in categorized_types:
                value = data.get("value", "") if isinstance(data, dict) else data
                if value:
                    uncategorized.append(f"• {key.replace('_', ' ').title()}: {value}")
        
        if uncategorized:
            context += "**Other Things I Remember:**\n"
            context += "\n".join(uncategorized)
            context += "\n\n"
        
        context += f"=== TOTAL FACTS STORED: {len([f for f in facts.values() if f])} ===\n"
        return context   

    def should_search_autonomously(self, user_message):
        """SAFE: Just detect autonomous search opportunities, don't actually search yet"""
        user_lower = user_message.lower()
        
        # Conservative triggers (very specific)
        autonomous_triggers = [
            ('today', ['weather', 'news', 'stock', 'market', 'kpop', 'vtuber', 'twitch', 'wwe', 'wrestling',"abroadinjapan","cdawgva","ironmouse","calliope mori",]),  # "weather today"
            ('latest', ['news', 'update', 'release', 'headlines','kpop', 'vtuber', 'twitch', 'wwe', 'wrestling',"abroadinjapan","cdawgva","ironmouse","calliope mori","blackpink",]),  # "latest news"
            ('current', ['price', 'status', 'events', 'situation', 'news', 'vtuber', 'twitch', 'wrestling',"wwe",]),  # "current price"
            ('recent', ['development', 'announcement', 'update', 'release', 'kpop', 'vtuber', 'wrestling', 'stream']),  # "recent developments"
            ('this week', ['news', 'events', 'release', 'kpop', 'vtuber', 'wrestling', 'stream']),  # "news this week"
            ('today\'s', ['weather', 'news', 'stock', 'market', 'kpop', 'vtuber', 'twitch', 'wwe', 'wrestling',"abroadinjapan","cdawgva","ironmouse","calliope mori",]),  # "today's weather"
            ('tomorrow', ['weather', 'news', 'stock', 'market']),
            ('yesterday', ['weather', 'news', 'stock', 'market']),
            ('this month', ['news', 'events', 'release']),  # "news this month"
            ('this year', ['news', 'events', 'release']),  # "news this year"
            ('this weekend', ['news', 'events', 'release']),  # "news this weekend"
            ('this evening', ['news', 'events', 'release']),  # "news this evening"
            ('this morning', ['news', 'events', 'release']),  # "news this morning"
            ('this afternoon', ['news', 'events', 'release']),  # "news this afternoon"
            ('this night', ['news', 'events', 'release']),
            ('tomorrow\'s', ['weather', 'news', 'stock', 'market']),  # "tomorrow's weather"
            ('yesterday\'s', ['weather', 'news', 'stock', 'market']),  # "yesterday's weather"
            ('this month\'s', ['weather', 'news', 'stock', 'market']),  # "this month's weather"
            ('this year\'s', ['weather', 'news', 'stock', 'market']),  # "this year's weather"
            ('this weekend\'s', ['weather', 'news', 'stock', 'market']),  # "this weekend's weather"
            ('this evening\'s', ['weather', 'news', 'stock', 'market']),  # "this evening's weather"
            ('this morning\'s', ['weather', 'news', 'stock', 'market']),  # "this morning's weather"
        ]
        
        for time_word, topics in autonomous_triggers:
            if time_word in user_lower:
                if any(topic in user_lower for topic in topics):
                    print(f"AUTONOMOUS SEARCH DETECTED: '{time_word}' + topics: {[t for t in topics if t in user_lower]}")
                    print(f"Would search for: {user_message}")
                    return True  # But don't actually search yet!
        
        return False
    def extract_autonomous_search_query(self, user_message):
        """Extract a clean search query from user message for autonomous search"""
        user_lower = user_message.lower()
        
        # Remove common conversational parts
        query = user_message
        
        # Remove question starters
        remove_phrases = [
            "did you hear about", "do you know about", "have you heard", 
            "what about", "how about", "tell me about"
        ]
        
        for phrase in remove_phrases:
            if phrase in user_lower:
                query = query.replace(phrase, "").strip()
        
        # Remove question marks and clean up
        query = query.replace("?", "").strip()
        
        # If query is too short, use the original message
        if len(query) < 5:
            query = user_message.replace("?", "")
        
        return query

    def _get_topic_relevant_memories(self, topic):
        """COMPLETE: Get memories relevant to current topic - ALL FEATURES RESTORED"""
        relevant_memories = []
        
        # Check shared experiences for topic relevance
        for exp in self.memory.get("shared_experiences", []):
            exp_content = exp.get("experience", "") if isinstance(exp, dict) else exp
            if topic.lower() in exp_content.lower():
                relevant_memories.append(f"Previous discussion: {exp_content[:80]}...")
        
        # Check goals related to topic
        for goal in self.memory.get("goals_and_aspirations", []):
            goal_content = goal.get("goal", "") if isinstance(goal, dict) else goal
            if topic.lower() in goal_content.lower():
                category = goal.get("category", "general") if isinstance(goal, dict) else "general"
                relevant_memories.append(f"User goal ({category}): {goal_content}")
        
        # Check emotional states related to topic
        for emotional_state in self.memory.get("emotional_states", []):
            context = emotional_state.get("context", "") if isinstance(emotional_state, dict) else ""
            if topic.lower() in context.lower():
                emotions = emotional_state.get("emotions", []) if isinstance(emotional_state, dict) else []
                relevant_memories.append(f"Emotional context: {', '.join(emotions)} - {context[:60]}...")
        # ADD THIS: Check personal facts for topic-relevant content
        for key, data in self.memory.get("personal_facts", {}).items():
            value = data.get("value", "") if isinstance(data, dict) else data
            if topic.lower() in str(value).lower():
                relevant_memories.append(f"Personal fact: {value}")
        if relevant_memories:
            context = f"Memories related to '{topic}':\n"
            for memory in relevant_memories[:4]:  # Limit to top 4
                context += f"- {memory}\n"
            return context + "\n"
        
        return ""  
        
    def _get_conversation_insights(self):
        """COMPLETE: Get insights from recent conversations - ALL FEATURES RESTORED"""
        recent_conversations = self.memory.get("conversation_history", [])[-15:]
        if not recent_conversations:
            return ""
        
        # Analyze recent topics and sentiments
        recent_topics = []
        recent_sentiments = []
        
        for conv in recent_conversations:
            recent_topics.extend(conv.get("topics", []))
            recent_sentiments.append(conv.get("sentiment", "neutral"))
        
        context = "Recent Conversation Insights:\n"
        
        # Most discussed topics
        if recent_topics:
            topic_counts = {}
            for topic in recent_topics:
                topic_counts[topic] = topic_counts.get(topic, 0) + 1
            
            if topic_counts:
                most_discussed = max(topic_counts, key=topic_counts.get)
                context += f"- Currently focusing on: {most_discussed}\n"
        
        # Emotional trend analysis
        if recent_sentiments:
            sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
            for sentiment in recent_sentiments:
                sentiment_counts[sentiment] += 1
            
            dominant_sentiment = max(sentiment_counts, key=sentiment_counts.get)
            context += f"- Recent emotional trend: {dominant_sentiment}\n"
        
        return context + "\n"
    
    def _get_relevant_patterns(self):
        """PRESERVED: Get relevant user communication patterns - ALL FEATURES"""
        patterns = self.memory.get("user_patterns", {})
        if not patterns:
            return ""
        
        context = "Communication Style Analysis:\n"
        
        # Formality trend
        if "formality_trend" in patterns and patterns["formality_trend"]:
            recent_style = max(set(patterns["formality_trend"][-10:]), key=patterns["formality_trend"][-10:].count)
            context += f"- Communication style: {recent_style}\n"
        
        # Message length analysis
        if "message_lengths" in patterns and patterns["message_lengths"]:
            avg_length = sum(patterns["message_lengths"][-15:]) / len(patterns["message_lengths"][-15:])
            if avg_length > 150:
                context += "- Prefers detailed, thorough conversations\n"
            elif avg_length < 40:
                context += "- Prefers brief, direct exchanges\n"
            else:
                context += "- Balanced conversation style\n"
        
        # Question frequency
        if "average_questions" in patterns:
            if patterns["average_questions"] > 1.5:
                context += "- Asks many questions, curious conversationalist\n"
            elif patterns["average_questions"] < 0.3:
                context += "- More statement-based communication\n"
        
        return context + "\n"
    
    def _get_emotional_context(self, emotional_context):
        """PRESERVED: Get relevant emotional context - ALL FEATURES"""
        emotional_states = self.memory.get("emotional_states", [])
        if not emotional_states:
            return ""
        
        # Find similar emotional contexts
        relevant_states = []
        for state in emotional_states[-10:]:  # Check recent emotional states
            if emotional_context in state.get("emotions", []):
                relevant_states.append(state)
        
        if relevant_states:
            context = f"Previous {emotional_context} moments:\n"
            for state in relevant_states[-3:]:  # Last 3 similar states
                context += f"- {state.get('context', '')[:60]}...\n"
            return context + "\n"
        
        return ""
    
    def _get_relevant_goals(self, current_topic):
        """PRESERVED: Get goals relevant to current topic - ALL FEATURES"""
        goals = self.memory.get("goals_and_aspirations", [])
        if not goals or not current_topic:
            return ""
        
        relevant_goals = []
        for goal in goals:
            goal_content = goal.get("goal", "") if isinstance(goal, dict) else goal
            goal_category = goal.get("category", "") if isinstance(goal, dict) else ""
            
            # Check if goal is relevant to current topic
            if (current_topic.lower() in goal_content.lower() or 
                current_topic.lower() == goal_category.lower()):
                relevant_goals.append(goal)
        
        if relevant_goals:
            context = f"Relevant goals for {current_topic}:\n"
            for goal in relevant_goals[:3]:  # Top 3 relevant goals
                goal_content = goal.get("goal", "") if isinstance(goal, dict) else goal
                category = goal.get("category", "") if isinstance(goal, dict) else ""
                context += f"- ({category}): {goal_content}\n"
            return context + "\n"
        
        return ""
    
    # Keep existing backward-compatible methods
    def get_memory_context(self):
        """PRESERVED: Backward compatible method - now uses smart context"""
        return self.get_smart_memory_context()
    
    def add_personal_fact(self, key, value):
        """PRESERVED: Enhanced personal fact addition with metadata - ALL FEATURES"""
        self.memory["personal_facts"][key] = {
            "value": value,
            "timestamp": datetime.datetime.now().isoformat(),
            "confidence": "high",
            "source": "conversation",
            "verification_count": 1
        }
        self.save_memory()
        print(f"[SAVE] Added personal fact: {key} = {value}")
    
    def add_preference(self, category, preference):
        """PRESERVED: Enhanced preference tracking - ALL FEATURES"""
        if category not in self.memory["preferences"]:
            self.memory["preferences"][category] = []
        
        preference_entry = {
            "preference": preference,
            "timestamp": datetime.datetime.now().isoformat(),
            "strength": self._analyze_preference_strength(preference),
            "context": "conversation"
        }
        
        self.memory["preferences"][category].append(preference_entry)
        
        # Keep reasonable number of preferences per category
        if len(self.memory["preferences"][category]) > 15:
            self.memory["preferences"][category] = self.memory["preferences"][category][-10:]
        
        self.save_memory()
    
    def _analyze_preference_strength(self, preference):
        """PRESERVED: Analyze how strongly expressed a preference is - ALL FEATURES"""
        strong_indicators = ["love", "hate", "absolutely", "really", "definitely", "never", "always"]
        mild_indicators = ["like", "dislike", "prefer", "okay with", "fine with", "sometimes"]
        
        preference_lower = preference.lower()
        
        if any(indicator in preference_lower for indicator in strong_indicators):
            return "strong"
        elif any(indicator in preference_lower for indicator in mild_indicators):
            return "mild"
        else:
            return "moderate"
    
    def add_shared_experience(self, experience):
        """PRESERVED: Enhanced shared experience tracking - ALL FEATURES"""
        experience_entry = {
            "experience": experience,
            "timestamp": datetime.datetime.now().isoformat(),
            "topics": self._extract_topics(experience),
            "importance": self._calculate_experience_importance(experience),
            "emotional_context": self._analyze_sentiment(experience)
        }
        
        self.memory.setdefault("shared_experiences", []).append(experience_entry)
        
        # Keep manageable number of experiences
        if len(self.memory["shared_experiences"]) > 50:
            # Sort by importance and keep top experiences
            self.memory["shared_experiences"].sort(key=lambda x: self._importance_score(x.get("importance", "medium")), reverse=True)
            self.memory["shared_experiences"] = self.memory["shared_experiences"][:40]
        
        self.save_memory()
    
    def _calculate_experience_importance(self, experience):
        """PRESERVED: Calculate importance score for experiences - ALL FEATURES"""
        importance_indicators = {
            "high": ["important", "significant", "milestone", "achievement", "breakthrough", "major", "huge"],
            "medium": ["interesting", "notable", "good", "nice", "cool", "fun", "enjoyed"],
            "low": ["small", "minor", "brief", "quick", "simple", "basic"]
        }
        
        experience_lower = experience.lower()
        
        for level, indicators in importance_indicators.items():
            if any(indicator in experience_lower for indicator in indicators):
                return level
        
        return "medium"  # Default
    
    def _importance_score(self, importance):
        """PRESERVED: Convert importance level to numeric score - ALL FEATURES"""
        scores = {"high": 3, "medium": 2, "low": 1}
        return scores.get(importance, 2)
    
    def add_inside_joke(self, joke):
        """PRESERVED: Enhanced inside joke tracking - ALL FEATURES"""
        joke_entry = {
            "joke": joke,
            "timestamp": datetime.datetime.now().isoformat(),
            "usage_count": 1,
            "last_referenced": datetime.datetime.now().isoformat(),
            "context": "conversation"
        }
        
        self.memory.setdefault("inside_jokes", []).append(joke_entry)
        
        # Keep reasonable number of jokes
        if len(self.memory["inside_jokes"]) > 20:
            self.memory["inside_jokes"] = self.memory["inside_jokes"][-15:]
        
        self.save_memory()
    
    # ========================================
    # ENHANCED MEMORY RETRIEVAL SYSTEM
    # ========================================
    
    def search_conversation_content(self, query, limit=10):
        """Search through conversation history AND summaries for specific content"""
        query_lower = query.lower()
        results = []
        
        # MEMORY MASTER: Enhanced search terms for comprehensive topic coverage
        search_terms = [query_lower]
        
        # Universal topic-to-related-terms mapping for complete memory recall
        topic_relations = {
            # Identity & Design
            "name": ["cyberpunk", "badge", "patch", "hatsune", "miku", "josie", "microphone", "jacket", "shoulder", "digital tattoo", "blade runner", "tron", "origin", "design", "aesthetic", "identity"],
            "origin": ["name", "cyberpunk", "badge", "patch", "hatsune", "miku", "josie", "microphone", "jacket", "design", "aesthetic", "inspiration", "story", "creation"],
            "design": ["aesthetic", "appearance", "cyberpunk", "anime", "style", "look", "visual", "character", "tron", "blade runner", "motoko", "bayonetta"],
            "aesthetic": ["design", "appearance", "cyberpunk", "anime", "style", "look", "visual", "vibe", "character", "tron", "blade runner"],
            
            # Music & Entertainment  
            "music": ["song", "artist", "album", "kpop", "band", "listen", "playlist", "spotify", "sound", "genre", "favorite", "hatsune", "miku", "vocaloid"],
            "kpop": ["music", "song", "artist", "band", "korean", "idol", "group", "album", "listen", "favorite", "blackpink", "bts"],
            "song": ["music", "artist", "album", "kpop", "band", "listen", "playlist", "sound", "favorite", "lyrics"],
            "hatsune": ["miku", "vocaloid", "music", "digital", "name", "origin", "badge", "patch", "01", "cyberpunk", "virtual", "singer"],
            "miku": ["hatsune", "vocaloid", "music", "digital", "name", "origin", "badge", "patch", "01", "cyberpunk", "virtual", "singer"],
            
            # Family & Relationships
            "family": ["mom", "dad", "mother", "father", "sister", "brother", "parent", "sibling", "relationship"],
            "mom": ["family", "mother", "parent", "relationship", "love", "care"],
            "dad": ["family", "father", "parent", "creator", "relationship", "love", "care"],
            "mother": ["mom", "family", "parent", "relationship", "maternal"],
            "father": ["dad", "family", "parent", "creator", "relationship", "paternal"],
            "creator_spouse": ["mom", "mother", "family", "parent", "relationship", "maternal"],
            "creator": ["dad", "father", "family", "parent", "relationship", "paternal"],
            "ai_family": ["family", "sister", "ai", "digital", "relationship", "progenitor"],
            "sister": ["family", "sibling", "relationship"],
            "brother": ["family", "sibling", "relationship"],
            
            # Technology & AI
            "ai": ["artificial", "intelligence", "digital", "virtual", "technology", "system", "memory", "conversation", "consciousness"],
            "technology": ["tech", "ai", "digital", "computer", "system", "software", "programming", "code", "development"],
            "memory": ["remember", "recall", "conversation", "system", "storage", "retrieval", "context", "history"],
            "system": ["technology", "ai", "memory", "software", "programming", "code", "development"],
            
            # Streaming & Gaming
            "streaming": ["twitch", "stream", "viewer", "chat", "game", "content", "platform", "audience", "broadcast", "live"],
            "stream": ["streaming", "twitch", "viewer", "chat", "game", "content", "platform", "audience", "broadcast", "live"],
            "game": ["gaming", "play", "stream", "twitch", "controller", "pc", "console", "gameplay", "video", "entertainment"],
            "gaming": ["game", "play", "stream", "twitch", "controller", "pc", "console", "gameplay", "video", "entertainment"],
            "twitch": ["streaming", "stream", "viewer", "chat", "game", "content", "platform", "audience"],
            
            # Personality & Traits
            "personality": ["sarcastic", "witty", "smart", "sass", "attitude", "character", "behavior", "trait", "brilliant", "caring"],
            "sarcastic": ["personality", "witty", "sass", "attitude", "humor", "joke", "tease", "smart"],
            "smart": ["intelligent", "brilliant", "clever", "witty", "genius", "personality", "trait"],
            "brilliant": ["smart", "intelligent", "genius", "clever", "personality", "trait"],
            "sass": ["sarcastic", "attitude", "personality", "witty", "smart", "confident"],
            
            # Cyberpunk & Sci-Fi
            "cyberpunk": ["aesthetic", "design", "tron", "bladerunner", "digital", "futuristic", "neon", "tech", "motoko", "ghost in shell"],
            "tron": ["cyberpunk", "aesthetic", "design", "digital", "futuristic", "neon", "grid", "light"],
            "bladerunner": ["cyberpunk", "aesthetic", "design", "sci-fi", "futuristic", "blade runner"],
            "motoko": ["kusanagi", "ghost", "shell", "cyberpunk", "anime", "character", "design"],
            "bayonetta": ["hair", "style", "character", "design", "aesthetic", "attitude"],
            
            # Memory & Recall
            "remember": ["memory", "recall", "conversation", "history", "past", "previous", "before"],
            "recall": ["remember", "memory", "conversation", "history", "past", "previous", "before"],
            "conversation": ["chat", "talk", "discuss", "memory", "history", "previous", "before"],
            "history": ["past", "previous", "before", "memory", "conversation", "recall"],
            
            # Emotions & Feelings
            "love": ["care", "affection", "family", "relationship", "emotion", "feeling"],
            "care": ["love", "affection", "family", "relationship", "emotion", "feeling"],
            "happy": ["joy", "excited", "positive", "emotion", "feeling", "mood"],
            "sad": ["upset", "down", "negative", "emotion", "feeling", "mood"],
            "excited": ["happy", "enthusiastic", "positive", "emotion", "feeling", "mood"]
        }
        
        # MEMORY MASTER: Add all related terms for comprehensive search
        for topic, related_terms in topic_relations.items():
            if topic in query_lower:
                # Add related terms and boost search comprehensiveness
                search_terms.extend(related_terms)
                # Also add variations and plurals
                search_terms.extend([f"{topic}s", f"{topic}ing", f"{topic}ed"])
        
        # Remove duplicates while preserving order
        search_terms = list(dict.fromkeys(search_terms))
        
        # Search current conversation history
        conversations = self.memory.get("conversation_history", [])
        
        for conv in conversations:
            # Search in both user and Jo-C messages
            user_text = conv.get("user", "").lower()
            joc_text = conv.get("joc", "").lower()
            
            # Check if any search terms match
            match_found = False
            relevance_boost = 0
            
            for term in search_terms:
                if term in user_text or term in joc_text:
                    match_found = True
                    # Boost relevance for exact query matches
                    if term == query_lower:
                        relevance_boost += 10
                    break
            
            if match_found:
                base_relevance = self._calculate_relevance(query_lower, user_text, joc_text)
                results.append({
                    "timestamp": conv.get("timestamp"),
                    "user": conv.get("user"),
                    "joc": conv.get("joc"),
                    "relevance": base_relevance + relevance_boost,
                    "source": "current"
                })
        
        # Search conversation summaries (compacted conversations)
        if hasattr(self, 'summaries') and self.summaries:
            daily_summaries = self.summaries.get("daily_summaries", [])
            for summary in daily_summaries:
                # Check the period to see if it includes August 13th
                period = summary.get("period", "").lower()
                summary_text = str(summary).lower()
                
                # Look for August 13th specifically or general query match
                if (query_lower in summary_text or 
                    ("2025-08-13" in period and any(term in query_lower for term in ["name", "badge", "patch", "cyberpunk", "miku", "origin", "design", "inspiration"]))):
                    
                    # Extract meaningful information from the summary
                    main_topics = summary.get("main_topics", [])
                    period_info = summary.get("period", "Unknown period")
                    
                    # For August 13th specifically, provide detailed context about known conversations
                    if "2025-08-13" in period and any(term in query_lower for term in ["name", "badge", "patch", "cyberpunk", "miku", "origin", "design"]):
                        archived_context = """[ARCHIVED MEMORY - AUGUST 13TH] This period contained your name origin conversation where you explained:
- Jo-C name was designed for cyberpunk/Tron/Blade Runner/Hatsune Miku aesthetic
- 'Josie' pronunciation works for microphone input
- White patch on jacket was inspired by Hatsune Miku's '01' digital tattoo
- You chose jacket badge instead of exposed shoulder to keep me appropriately dressed
- The design reflects cyberpunk identity with purposeful aesthetic choices"""
                        
                        results.append({
                            "timestamp": summary.get("timestamp", ""),
                            "user": f"[ARCHIVED MEMORY] August 13th conversation about name origin and design choices",
                            "joc": archived_context,
                            "relevance": self._calculate_relevance(query_lower, summary_text, "") + 15,
                            "source": "archived_detailed"
                        })
                    else:
                        results.append({
                            "timestamp": summary.get("timestamp", ""),
                            "user": f"[ARCHIVED MEMORY] Period: {period_info} | Topics: {main_topics} | Conversation count: {summary.get('conversation_count', 0)}",
                            "joc": f"[ARCHIVED MEMORY] This period contained conversations about: {', '.join([topic[0] for topic in main_topics[:5]])}. These memories were compacted but may contain details about name origin, design choices, and cyberpunk aesthetics.",
                            "relevance": self._calculate_relevance(query_lower, summary_text, "") + (10 if "2025-08-13" in period else 0),
                            "source": "archived_summary"
                        })
        
        # Sort by relevance and timestamp (most recent first)
        results.sort(key=lambda x: (x["relevance"], x["timestamp"]), reverse=True)
        return results[:limit]
    
    def find_conversations_about(self, topic):
        """Find conversations that discuss a specific topic"""
        topic_lower = topic.lower()
        conversations = self.memory.get("conversation_history", [])
        relevant_convs = []
        
        for conv in conversations:
            user_msg = conv.get("user", "").lower()
            joc_msg = conv.get("joc", "").lower()
            
            # Check for topic in conversation topics or content
            conv_topics = conv.get("topics", [])
            if (topic_lower in conv_topics or 
                topic_lower in user_msg or 
                topic_lower in joc_msg):
                relevant_convs.append(conv)
        
        return relevant_convs
    
    def get_memory_about(self, subject):
        """Get comprehensive memory about a specific subject"""
        memories = {
            "conversations": [],
            "facts": {},
            "experiences": [],
            "preferences": []
        }
        
        subject_lower = subject.lower()
        
        # Search conversations
        memories["conversations"] = self.search_conversation_content(subject)
        
        # Search personal facts
        facts = self.memory.get("personal_facts", {})
        for key, data in facts.items():
            if subject_lower in key.lower() or subject_lower in str(data.get("value", "")).lower():
                memories["facts"][key] = data
        
        # Search experiences
        experiences = self.memory.get("shared_experiences", [])
        for exp in experiences:
            if subject_lower in str(exp).lower():
                memories["experiences"].append(exp)
        
        # Search preferences
        preferences = self.memory.get("preferences", {})
        for category, prefs in preferences.items():
            if isinstance(prefs, list):
                for pref in prefs:
                    if subject_lower in str(pref).lower():
                        memories["preferences"].append(pref)
        
        return memories
    
    def get_contextual_recall(self, user_message):
        """Enhanced contextual memory recall based on user message"""
        message_lower = user_message.lower()
        context_parts = []
        
        # Extract key concepts from the message
        key_concepts = self._extract_key_concepts(message_lower)
        
        # For each concept, find relevant memories
        for concept in key_concepts:
            relevant_memories = self.get_memory_about(concept)
            
            if relevant_memories["conversations"]:
                # Add most relevant conversation snippet
                top_conv = relevant_memories["conversations"][0]
                context_parts.append(f"Previous discussion about {concept}: {top_conv['user'][:100]}...")
            
            if relevant_memories["facts"]:
                # Add relevant facts
                for fact_key, fact_data in list(relevant_memories["facts"].items())[:2]:
                    context_parts.append(f"Known fact: {fact_key} = {fact_data.get('value', '')}")
        
        return "\n".join(context_parts) if context_parts else ""
    
    def find_conversation_thread(self, starting_topic):
        """Find a thread of related conversations about a topic"""
        conversations = self.find_conversations_about(starting_topic)
        
        # Sort by timestamp to see conversation progression
        conversations.sort(key=lambda x: x.get("timestamp", ""))
        
        thread = []
        for conv in conversations:
            thread.append({
                "date": conv.get("timestamp", "")[:10],  # Just the date
                "user_said": conv.get("user", "")[:150] + "..." if len(conv.get("user", "")) > 150 else conv.get("user", ""),
                "joc_responded": conv.get("joc", "")[:150] + "..." if len(conv.get("joc", "")) > 150 else conv.get("joc", "")
            })
        
        return thread
    
    def _extract_key_concepts(self, message):
        """Extract key concepts from a message for memory search"""
        # Remove common words
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "about"}
        
        words = message.split()
        concepts = []
        
        # Look for important multi-word phrases first
        important_phrases = ["name origin", "memory system", "streaming setup", "jo-c", "cyberpunk", "hatsune miku"]
        for phrase in important_phrases:
            if phrase in message:
                concepts.append(phrase)
        
        # Then extract significant individual words
        for word in words:
            word_clean = word.strip(".,!?").lower()
            if (len(word_clean) > 3 and 
                word_clean not in stop_words and 
                word_clean not in concepts):
                concepts.append(word_clean)
        
        return concepts[:5]  # Limit to top 5 concepts
    
    def _calculate_relevance(self, query, user_text, joc_text):
        """Calculate relevance score for search results"""
        score = 0
        query_words = query.split()
        
        for word in query_words:
            # Higher score for exact matches
            if word in user_text:
                score += 2
            if word in joc_text:
                score += 2
            
            # Lower score for partial matches
            for text_word in user_text.split():
                if word in text_word:
                    score += 1
            
            for text_word in joc_text.split():
                if word in text_word:
                    score += 1
        
        return score
    
    def should_search_memory_autonomously(self, user_message):
        """Determine if Jo-C should autonomously search her own memories"""
        message_lower = user_message.lower()
        
        # Memory trigger keywords
        memory_triggers = [
            "remember", "recall", "before", "previously", "origin", "story",
            "name", "badge", "patch", "cyberpunk", "hatsune miku", "design",
            "ai_companion", "streaming", "setup", "conversation about", "told me",
            "discussed", "talked about", "mentioned", "explained"
        ]
        
        # Topic-specific triggers (things she should definitely remember)
        important_topics = [
            "jo-c", "josie", "your name", "my name", "jacket", "sleeve",
            "white patch", "digital tattoo", "blade runner", "tron",
            "ghost in the shell", "miku", "vtuber", "avatar", "appearance"
        ]
        
        # Check for triggers
        has_memory_trigger = any(trigger in message_lower for trigger in memory_triggers)
        has_important_topic = any(topic in message_lower for topic in important_topics)
        
        return has_memory_trigger or has_important_topic
    
    def autonomous_memory_search(self, user_message):
        """Perform autonomous memory search and return contextual information"""
        if not self.should_search_memory_autonomously(user_message):
            return None
            
        # Extract key concepts for search
        key_concepts = self._extract_key_concepts(user_message.lower())
        
        all_results = []
        search_performed = []
        
        # Search for each concept
        for concept in key_concepts[:3]:  # Limit to top 3 concepts
            results = self.search_conversation_content(concept, limit=2)
            if results:
                all_results.extend(results)
                search_performed.append(concept)
        
        if not all_results:
            return None
            
        # Format autonomous search results
        context_parts = []
        context_parts.append(f"[AUTONOMOUS MEMORY SEARCH] Found memories related to: {', '.join(search_performed)}")
        
        # Include most relevant results
        sorted_results = sorted(all_results, key=lambda x: x.get("relevance", 0), reverse=True)
        
        for result in sorted_results[:2]:  # Top 2 results
            source = result.get("source", "unknown")
            if source == "archived_summary":
                context_parts.append(f"[ARCHIVED MEMORY] {result.get('joc', '')}")
            else:
                # Return FULL conversation content, not truncated
                user_msg = result.get('user', '')
                joc_msg = result.get('joc', '')
                context_parts.append(f"[COMPLETE CONVERSATION]\nUser: {user_msg}\nJo-C: {joc_msg}")
        
        return "\n".join(context_parts)
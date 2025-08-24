# Jo-C Communication Systems - Complete Technical Documentation

**Date Created:** August 2, 2025  
**Last Updated:** August 16, 2025  
**Status:** MODULAR ARCHITECTURE - All communication systems integrated through SystemOrchestrator  
**Key Achievement:** Complete communication systems coordinated through modular architecture

---

## COMMUNICATION SYSTEMS OVERVIEW (MODULAR ARCHITECTURE)

Jo-C's communication systems now operate within the modular architecture, coordinated through the SystemOrchestrator. All communication capabilities including TTS, Vision, Web Search, Avatar control, and STT are initialized and managed through centralized orchestration, providing seamless integration with the ConversationEngine and MemoryOperations.

### **Modular Communication Integration:**
- **SystemOrchestrator:** All communication systems initialized in Phase 2 (Communication Systems)
- **ConversationEngine:** Direct integration with all communication capabilities
- **MemoryOperations:** Communication analytics and usage tracking
- **ConfigurationManager:** Communication system configuration and settings

### Communication Architecture (Modular Design)
```
Communication Systems (Modular)
├── SystemOrchestrator Coordination
│   ├── Phase 2: Communication Systems Initialization
│   ├── Component Dependency Management
│   ├── Error Handling and Graceful Degradation
│   └── Status Reporting and Health Monitoring
├── Voice Output (TTS)
│   ├── Edge TTS Integration through Orchestrator
│   ├── Ava Neural Voice
│   ├── Threaded Audio Processing
│   └── ConversationEngine Integration
├── Visual Perception (Vision)
│   ├── Screenshot Capture via Orchestrator
│   ├── Claude Vision API
│   ├── Multi-Monitor Support
│   └── Trigger Detection in ConversationEngine
├── Information Access (Web Search)
│   ├── Brave Search API through Orchestrator
│   ├── DuckDuckGo Fallback
│   ├── Content Extraction
│   └── Autonomous Search in ConversationEngine
├── Avatar Control (PyVTS)
│   ├── PyVTS Client Integration
│   ├── Parameter Control
│   ├── Expression Mapping
│   └── Avatar Controller through Orchestrator
├── Speech Input (STT)
│   ├── OpenAI Whisper API
│   ├── Voice Input Handler
│   ├── Global Hotkey Support
│   └── Unified Voice/Text Processing
└── Expression System
    ├── Text Pattern Recognition
    ├── Avatar Integration
    └── Emotional Expression Mapping
```

---

## VOICE OUTPUT SYSTEM (TTS)

### **File:** `communication/tts.py`
**Purpose:** Complete text-to-speech system using Edge TTS with Ava Neural voice  
**Status:** FULLY OPERATIONAL - Ready with Ava voice

#### **Core TTS Features**
- **Edge TTS Integration** - Microsoft Edge TTS engine
- **Ava Neural Voice** - Jo-C's signature voice (en-US-AvaNeural)
- **Threaded Processing** - Non-blocking audio generation and playback
- **Pygame Audio** - Reliable audio playback system
- **Voice Testing** - Built-in voice testing capabilities

#### **Key Methods**

##### `__init__(voice="en-US-AvaNeural")`
**Purpose:** Initialize TTS system with Ava voice as default  
```python
def __init__(self, voice="en-US-AvaNeural"):
    self.voice = voice
    self.is_available = TTS_AVAILABLE
    self.is_initialized = False
    
    if self.is_available:
        self.initialize_pygame()
```

##### `speak(text, voice=None)`
**Purpose:** Synchronous text-to-speech conversion and playback  
**Features:**
- Text preprocessing and cleanup
- Edge TTS audio generation
- Immediate audio playback
- Error handling and fallback

```python
def speak(self, text, voice=None):
    if not self.is_ready():
        return False
    
    # Preprocess text for TTS
    clean_text = self.preprocess_text(text)
    
    # Generate and play audio
    return asyncio.run(self._generate_and_play_audio(clean_text, voice))
```

##### `speak_in_thread(text, voice=None)`
**Purpose:** Asynchronous text-to-speech for UI responsiveness  
**Features:**
- Background thread execution
- Non-blocking operation
- GUI integration support

```python
def speak_in_thread(self, text, voice=None):
    if not self.is_ready():
        return False
    
    def speak_worker():
        self.speak(text, voice)
    
    threading.Thread(target=speak_worker, daemon=True).start()
    return True
```

##### `preprocess_text(text)`
**Purpose:** Clean and prepare text for optimal TTS output  
**Text Processing:**
- Remove action text (e.g., "*adjusts glasses*")
- Clean markdown formatting
- Handle special characters
- Optimize for natural speech

```python
def preprocess_text(self, text):
    # Remove action text in asterisks
    text = re.sub(r'\*[^*]*\*', '', text)
    
    # Remove markdown formatting
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)  # Links
    text = re.sub(r'[*_`]', '', text)  # Bold, italic, code
    
    # Clean up whitespace
    text = ' '.join(text.split())
    
    return text
```

#### **TTS Configuration**
```python
TTS_SETTINGS = {
    "voice": "en-US-AvaNeural",          # Jo-C's signature voice
    "rate": "+10%",                      # Slightly faster speech
    "pitch": "+0Hz",                     # Natural pitch
    "output_format": "audio-24khz-48kbitrate-mono-mp3"
}

PYGAME_SETTINGS = {
    "frequency": 22050,                  # Audio quality
    "size": -16,                        # 16-bit audio
    "channels": 2,                      # Stereo output
    "buffer": 512                       # Low latency buffer
}
```

#### **TTS Status Indicators**
- **READY** - Edge TTS available, pygame initialized
- **LIMITED** - TTS available but pygame initialization failed
- **UNAVAILABLE** - Edge TTS not installed

---

## VISUAL PERCEPTION SYSTEM (VISION)

### **File:** `communication/vision.py`
**Purpose:** Screen capture and analysis using Claude Vision API  
**Status:** OPERATIONAL - Basic Claude Vision (advanced features rolled back)

#### **Core Vision Features**
- **Screenshot Capture** - Full screen and multi-monitor support
- **Claude Vision API** - Advanced image analysis capabilities
- **Memory Integration** - Context-aware visual analysis
- **Privacy Controls** - Screenshot handling and cleanup
- **Multi-Monitor Support** - Primary monitor detection

#### **Key Methods**

##### `__init__(client=None, memory=None, system_prompt="")`
**Purpose:** Initialize vision system with Claude client and memory integration  
```python
def __init__(self, client=None, memory=None, system_prompt=""):
    self.client = client
    self.memory = memory
    self.system_prompt = system_prompt
    self.is_available = SCREEN_CAPTURE_AVAILABLE
```

##### `process_screenshot(user_prompt="Look at my screen")`
**Purpose:** Complete screenshot capture and analysis workflow  
**Features:**
- Screenshot capture with error handling
- Image preprocessing and optimization
- Claude Vision API analysis
- Memory integration for context
- Response generation with visual context

```python
def process_screenshot(self, user_prompt="Look at my screen"):
    try:
        # Capture screenshot
        image_data, error = self.take_screenshot()
        if error:
            return f"*squints at screen* {error}"
        
        # Analyze with Claude Vision
        response = self.analyze_image(image_data, user_prompt)
        
        # Add to memory if available
        if self.memory:
            self.memory.add_conversation(user_prompt, response)
        
        return response
    
    except Exception as e:
        return f"*blinks rapidly* Vision processing failed: {str(e)}"
```

##### `take_screenshot()`
**Purpose:** Capture and prepare screenshot for analysis  
**Features:**
- Multi-monitor primary display detection
- Image resizing for API efficiency
- Base64 encoding for Claude Vision
- Error handling and validation

```python
def take_screenshot(self):
    if not SCREEN_CAPTURE_AVAILABLE:
        return None, "Screen capture not available - install Pillow"
    
    try:
        # Capture primary monitor
        screenshot = ImageGrab.grab()
        
        # Resize for API efficiency (max 1024px width)
        if screenshot.width > 1024:
            ratio = 1024 / screenshot.width
            new_height = int(screenshot.height * ratio)
            screenshot = screenshot.resize((1024, new_height), PIL.Image.Resampling.LANCZOS)
        
        # Convert to base64
        buffer = BytesIO()
        screenshot.save(buffer, format='PNG', optimize=True)
        image_data = base64.b64encode(buffer.getvalue()).decode()
        
        return image_data, None
    
    except Exception as e:
        return None, f"Screenshot capture failed: {str(e)}"
```

##### `analyze_image(image_data, user_prompt)`
**Purpose:** Send image to Claude Vision API for analysis  
**Features:**
- Claude Vision API integration
- Context-aware analysis prompts
- Memory-informed responses
- Error handling and fallback

#### **Vision System Configuration**
```python
VISION_SETTINGS = {
    "max_image_width": 1024,             # API efficiency
    "image_format": "PNG",               # Optimal quality
    "compression": "optimize",           # Size optimization
    "model": "claude-3-5-sonnet-20241022" # Claude Vision model
}

SCREENSHOT_SETTINGS = {
    "primary_monitor_only": True,        # Focus on main display
    "include_cursor": False,             # Clean screenshots
    "cleanup_temp_files": True           # Privacy protection
}
```

---

## WEB SEARCH SYSTEM

### **File:** `communication/web_search.py`
**Purpose:** Real-time internet search with Brave API and DuckDuckGo fallback  
**Status:** FULLY OPERATIONAL - Brave API + DuckDuckGo fallback ready

#### **Core Search Features**
- **Brave Search API** - Primary search engine with API key
- **DuckDuckGo Fallback** - Reliable backup search method
- **Content Extraction** - Full page content retrieval
- **Result Processing** - Quality filtering and ranking
- **Session Management** - Persistent HTTP sessions

#### **Key Methods**

##### `__init__()`
**Purpose:** Initialize search system with dual search engines  
```python
def __init__(self):
    self.session = requests.Session()
    self.session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...'
    })
    
    # Brave API setup
    self.brave_api_key = os.getenv('BRAVE_SEARCH_API_KEY')
    
    # DuckDuckGo fallback
    self.ddg_base_url = "https://duckduckgo.com"
```

##### `search_and_fetch(query, num_results=5)`
**Purpose:** Main search method with automatic fallback  
**Features:**
- Primary Brave API search
- Automatic DuckDuckGo fallback
- Content fetching and extraction
- Result validation and filtering

```python
def search_and_fetch(self, query, num_results=5):
    # Try Brave API first
    if self.brave_api_key:
        results, error = self.search_with_brave(query, num_results)
        if results:
            return self._fetch_and_extract_content(results), None
    
    # Fallback to DuckDuckGo
    results, error = self.search_with_duckduckgo(query, num_results)
    if results:
        return self._fetch_and_extract_content(results), None
    
    return None, "Both search methods failed"
```

##### `search_with_brave(query, num_results=5)`
**Purpose:** Primary search using Brave Search API  
**Features:**
- Official Brave Search API integration
- Structured result data
- High-quality search results
- Rate limiting compliance

```python
def search_with_brave(self, query, num_results=5):
    if not self.brave_api_key:
        return None, "Brave API key not available"
    
    try:
        url = "https://api.search.brave.com/res/v1/web/search"
        headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.brave_api_key
        }
        params = {
            "q": query,
            "count": num_results,
            "text_decorations": False,
            "search_lang": "en",
            "country": "US"
        }
        
        response = self.session.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        return self._process_brave_results(data), None
    
    except Exception as e:
        return None, f"Brave search failed: {str(e)}"
```

##### `search_with_duckduckgo(query, num_results=5)`
**Purpose:** Fallback search using DuckDuckGo  
**Features:**
- No API key required
- Reliable fallback option
- HTML parsing and extraction
- Rate limiting and politeness

#### **Search Configuration**
```python
BRAVE_API_SETTINGS = {
    "base_url": "https://api.search.brave.com/res/v1/web/search",
    "default_count": 5,
    "language": "en",
    "country": "US",
    "safe_search": "moderate"
}

DUCKDUCKGO_SETTINGS = {
    "base_url": "https://duckduckgo.com",
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    "timeout": 10,
    "max_retries": 3
}

CONTENT_EXTRACTION = {
    "max_content_length": 5000,         # Limit content size
    "extract_text_only": True,          # Clean text extraction
    "remove_scripts": True,             # Security and cleanliness
    "timeout": 15                       # Page fetch timeout
}
```

---

## VTUBE STUDIO INTEGRATION

### **File:** `communication/simple_vtube_client.py`
**Purpose:** VTube Studio WebSocket client for avatar control  
**Status:** READY - VTube Studio client ready for connection

#### **Core VTube Features**
- **WebSocket Connection** - Direct VTube Studio API communication
- **Parameter Injection** - Real-time avatar parameter control
- **Authentication Management** - Secure plugin authentication
- **Custom Parameters** - Jo-C specific avatar parameters
- **Expression Mapping** - Facial expression control system

#### **Key Methods**

##### `start_connection()`
**Purpose:** Initialize VTube Studio connection in background thread  
```python
def start_connection(self):
    if self.connection_thread and self.connection_thread.is_alive():
        return True
    
    self.connection_thread = threading.Thread(
        target=self._connection_worker, 
        daemon=True
    )
    self.connection_thread.start()
    return True
```

##### `set_parameter(parameter_name, value)`
**Purpose:** Direct avatar parameter manipulation  
**Features:**
- Real-time parameter injection
- Value validation and clamping
- Async operation support
- Error handling and recovery

##### `initialize_joc_parameters()`
**Purpose:** Setup Jo-C specific avatar parameters  
**Jo-C Parameters:**
```python
joc_parameters = {
    "JoC_MouthOpen": {"min": 0.0, "max": 1.0, "default": 0.0},
    "JoC_MouthSmile": {"min": -1.0, "max": 1.0, "default": 0.0},
    "JoC_EyeOpenLeft": {"min": 0.0, "max": 1.0, "default": 0.75},
    "JoC_EyeOpenRight": {"min": 0.0, "max": 1.0, "default": 0.75},
    "JoC_BrowLeftY": {"min": -1.0, "max": 1.0, "default": 0.0},
    "JoC_BrowRightY": {"min": -1.0, "max": 1.0, "default": 0.0},
    "JoC_HeadX": {"min": -1.0, "max": 1.0, "default": 0.0},
    "JoC_HeadY": {"min": -1.0, "max": 1.0, "default": 0.0},
    "JoC_Expression": {"min": 0.0, "max": 10.0, "default": 0.0}
}
```

---

## EXPRESSION SYSTEM

### **File:** `communication/expressions.py`
**Purpose:** Text pattern recognition and VRM expression integration  
**Status:** READY - Expression parsing and VRM integration ready

#### **Core Expression Features**
- **Pattern Recognition** - Detect expressions in text responses
- **VRM Integration** - Control VRM avatar expressions
- **Expression Mapping** - Text to visual expression translation
- **Timing Control** - Expression duration and transitions

#### **Expression Patterns**
```python
EXPRESSION_PATTERNS = {
    r'\*adjusts glasses\*': 'thoughtful',
    r'\*runs hand through hair\*': 'nervous',
    r'\*smirks\*': 'smug',
    r'\*blinks\*': 'surprised',
    r'\*stretches\*': 'relaxed',
    r'\*taps temple\*': 'thinking'
}
```

---

## COMMUNICATION SYSTEM INTEGRATION

### **Unified System Initialization**
```python
# In main.py initialize_communication_systems()
def initialize_communication_systems(self):
    # TTS System
    self.tts_manager = TTSManager(voice="en-US-AvaNeural")
    
    # Web Search System
    self.web_searcher = WebSearcher()
    
    # Vision System with memory integration
    self.vision_manager = VisionManager(
        client=self.client,
        memory=self.memory,
        system_prompt=self._get_system_prompt()
    )
    
    # VTube Studio Integration
    self.vtube_client = SimpleVTubeClient()
    
    # Expression System
    self.expression_manager = ExpressionManager()
```

### **GUI Integration Pattern**
```python
# Dependency injection into GUI
self.tts_manager = app.tts_manager
self.vision_manager = app.vision_manager
self.web_searcher = app.web_searcher
self.vtube_client = app.vtube_client
self.expression_manager = app.expression_manager

# Feature buttons in GUI
if self.tts_manager and self.tts_manager.is_ready():
    tts_btn = tk.Button(text="[TTS] Test Voice", command=self.test_voice)

if self.vision_manager and self.vision_manager.is_ready():
    vision_btn = tk.Button(text="[VISION] Look at Screen", command=self.look_at_screen)

if self.vtube_client:
    vtube_btn = tk.Button(text="[VTUBE] Connect", command=self.connect_vtube)
```

---

## SYSTEM STATUS AND HEALTH

### **Communication Systems Status**
- **TTS System:** READY - Edge TTS with Ava voice operational
- **Vision System:** OPERATIONAL - Basic Claude Vision available
- **Web Search:** READY - Brave API + DuckDuckGo fallback active
- **VTube Studio:** READY - WebSocket client ready for connection
- **Expression System:** READY - Pattern recognition and VRM integration

### **Performance Characteristics**
- **TTS Latency:** ~2-3 seconds for typical responses
- **Vision Processing:** ~5-10 seconds for screenshot analysis
- **Web Search Speed:** ~2-5 seconds for search results
- **VTube Connection:** ~3-5 seconds for initial connection
- **Expression Response:** Real-time pattern detection

### **Integration Health**
- **Memory Integration:** All systems integrated with Jo-C's memory
- **GUI Integration:** All systems accessible through desktop interface
- **Cross-Platform:** Systems work across desktop and Discord platforms
- **Error Handling:** Robust error handling with graceful degradation

---

## TROUBLESHOOTING

### **TTS Issues**
**Problem:** No audio output or TTS not working  
**Solution:** Verify Edge TTS installation: `pip install edge-tts pygame`

**Problem:** Audio playback fails  
**Solution:** Check pygame mixer initialization, verify audio drivers

### **Vision Issues**
**Problem:** Screenshot capture fails  
**Solution:** Install Pillow: `pip install Pillow`, check screen permissions

**Problem:** Claude Vision analysis fails  
**Solution:** Verify Anthropic API key, check image size limits

### **Web Search Issues**
**Problem:** Search results not returned  
**Solution:** Check Brave API key, verify internet connection, test DuckDuckGo fallback

**Problem:** Content extraction fails  
**Solution:** Check target website accessibility, verify request headers

### **VTube Studio Issues**
**Problem:** Connection to VTube Studio fails  
**Solution:** Ensure VTube Studio running, WebSocket API enabled, check port 8001

**Problem:** Parameter injection not working  
**Solution:** Verify authentication, check parameter mapping in VTube Studio

---

## FUTURE ENHANCEMENT OPPORTUNITIES

### **TTS Enhancements**
- Voice selection interface for different personalities
- Real-time voice modulation for emotional expression
- Custom voice training for Jo-C specific characteristics

### **Vision Improvements**
- Multi-monitor selective capture
- Advanced image preprocessing
- Computer vision integration for UI element detection

### **Search Capabilities**
- Search result caching and indexing
- Advanced query processing and refinement
- Integration with specialized search APIs

### **Avatar Integration**
- Complete expression mapping system
- Real-time lip sync integration
- Emotional expression automation

The communication systems provide Jo-C with comprehensive sensory and interaction capabilities, enabling her to see, speak, search, and express herself through multiple channels while maintaining integration with her advanced memory and personality systems.
#!/usr/bin/env python3
"""
PyVTS Client - Professional VTuber Studio Integration
===================================================
Using the pyvts library for reliable VTuber Studio API communication.
Replaces our custom WebSocket client with a community-maintained solution.
"""

import asyncio
import logging
import threading
import time
from typing import Optional, Callable, Dict, Any

try:
    import pyvts
except ImportError:
    print("[ERROR] pyvts not installed. Run: pip install pyvts")
    pyvts = None

logger = logging.getLogger(__name__)

class PyVTSClient:
    """Professional VTuber Studio client using pyvts library."""
    
    def __init__(self, plugin_name="Jo-C AI Avatar Controller", developer_name="Jo-C Development Team"):
        if not pyvts:
            raise ImportError("pyvts library required. Run: pip install pyvts")
        
        self.plugin_name = plugin_name
        self.developer_name = developer_name
        
        # pyvts client  
        self.vts = pyvts.vts(
            plugin_info={
                "plugin_name": plugin_name,
                "developer": developer_name,
                "authentication_token_path": "./vts_auth_token.txt"
            }
        )
        
        # Connection state
        self.connected = False
        self.authenticated = False
        self.running = False
        
        # Callbacks
        self.on_connected: Optional[Callable] = None
        self.on_disconnected: Optional[Callable] = None
        self.on_authenticated: Optional[Callable] = None
        
        # Threading
        self.loop = None
        self.loop_thread = None
        
        # Request serialization
        self.request_lock = None
        
        logger.info(f"[PYVTS] PyVTS client initialized: {plugin_name}")
    
    def start_connection(self):
        """Start connection in background thread."""
        if self.running:
            return
        
        self.running = True
        self.loop_thread = threading.Thread(target=self._run_connection_loop, daemon=True)
        self.loop_thread.start()
        logger.info("[PYVTS] Starting connection thread...")
    
    def _run_connection_loop(self):
        """Run the connection loop with dedicated event loop."""
        try:
            # Create dedicated event loop
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            # Create request lock for serialization
            self.request_lock = asyncio.Lock()
            
            # Run connection
            self.loop.run_until_complete(self._connect_and_maintain())
            
        except Exception as e:
            logger.error(f"[PYVTS] Connection loop failed: {e}")
        finally:
            self.running = False
    
    async def _connect_and_maintain(self):
        """Connect and maintain connection using pyvts."""
        try:
            logger.info("[PYVTS] Connecting to VTuber Studio...")
            
            # Connect using pyvts
            await self.vts.connect()
            self.connected = True
            logger.info("[PYVTS] Connected successfully!")
            
            # Trigger callback
            if self.on_connected:
                self.on_connected()
            
            # Request authentication
            logger.info("[PYVTS] Requesting authentication...")
            await self.vts.request_authenticate_token()
            
            # Authenticate using the token
            auth_response = await self.vts.request_authenticate()
            
            # Handle both boolean and dict responses
            if isinstance(auth_response, bool) and auth_response:
                self.authenticated = True
                logger.info("[PYVTS] Authentication successful!")
            elif isinstance(auth_response, dict) and auth_response.get("data", {}).get("authenticated", False):
                self.authenticated = True
                logger.info("[PYVTS] Authentication successful!")
            else:
                logger.error(f"[PYVTS] Authentication failed: {auth_response}")
                return
            
            # Trigger callback
            if self.on_authenticated:
                self.on_authenticated()
            
            # Create and initialize Jo-C parameters
            try:
                await self.create_joc_parameters()
                await self.initialize_joc_parameters()
            except Exception as e:
                logger.warning(f"[PYVTS] Parameter setup failed: {e}")
            
            # Keep connection alive
            while self.running:
                await asyncio.sleep(5)
                # pyvts handles keepalive automatically
                logger.debug("[PYVTS] Connection maintained...")
            
        except Exception as e:
            logger.error(f"[PYVTS] Connection error: {e}")
        finally:
            self.connected = False
            self.authenticated = False
            if self.on_disconnected:
                self.on_disconnected()
    
    async def set_parameter(self, parameter_name: str, value: float) -> bool:
        """Set a parameter value using pyvts."""
        if not self.authenticated:
            return False
        
        try:
            # Serialize requests to prevent recv conflicts
            async with self.request_lock:
                # Use pyvts to set parameter - try direct parameter injection
                request_data = {
                    "apiName": "VTubeStudioPublicAPI",
                    "apiVersion": "1.0",
                    "requestID": "setParam",
                    "messageType": "InjectParameterDataRequest",
                    "data": {
                        "parameterValues": [
                            {
                                "id": parameter_name,
                                "value": value
                            }
                        ]
                    }
                }
                
                await self.vts.request(request_data)
                logger.debug(f"[PYVTS] Set {parameter_name} = {value}")
                return True
            
        except Exception as e:
            logger.error(f"[PYVTS] Failed to set parameter {parameter_name}: {e}")
            return False
    
    async def trigger_hotkey(self, hotkey_id: str) -> bool:
        """Trigger a VTuber Studio hotkey using pyvts."""
        if not self.authenticated:
            return False
        
        try:
            # Use pyvts to trigger hotkey
            await self.vts.request(pyvts.vts_request.requestTriggerHotkey(
                hotkeyID=hotkey_id
            ))
            logger.info(f"[PYVTS] Triggered hotkey: {hotkey_id}")
            return True
            
        except Exception as e:
            logger.error(f"[PYVTS] Failed to trigger hotkey {hotkey_id}: {e}")
            return False
    
    async def get_hotkeys(self) -> list:
        """Get list of available hotkeys."""
        if not self.authenticated:
            return []
        
        try:
            response = await self.vts.request(pyvts.vts_request.requestHotkeysInCurrentModel())
            hotkeys = response.get("data", {}).get("availableHotkeys", [])
            logger.info(f"[PYVTS] Found {len(hotkeys)} hotkeys")
            return hotkeys
            
        except Exception as e:
            logger.error(f"[PYVTS] Failed to get hotkeys: {e}")
            return []
    
    async def create_joc_parameters(self) -> bool:
        """Create Jo-C custom parameters in VTuber Studio using direct parameter injection."""
        if not self.authenticated:
            return False
        
        try:
            # VTuber Studio automatically creates custom parameters when you first inject them
            # So we'll create parameters by injecting them with default values
            joc_parameters = [
                ("JoC_Annoyed", 0.0),        # Triggers annoyed.exp3 (0=off, 1=on)
                ("JoC_Happy", 0.0),          # Triggers happy.exp3 (0=off, 1=on)
                ("JoC_Smug", 0.0),           # Triggers smug.exp3 (0=off, 1=on)
                ("JoC_Surprised", 0.0),      # Triggers surprised.exp3 (0=off, 1=on)
                ("JoC_Thinking", 0.0),       # Triggers thinking.exp3 (0=off, 1=on)
                ("JoC_Glasses_Off", 0.0),    # Triggers glasses.exp3 (0=glasses on, 1=glasses off)
            ]
            
            created_count = 0
            
            # Create each parameter by injecting it
            for param_name, default_val in joc_parameters:
                try:
                    # VTuber Studio creates custom parameters automatically when first used
                    async with self.request_lock:
                        request_data = {
                            "apiName": "VTubeStudioPublicAPI",
                            "apiVersion": "1.0",
                            "requestID": "injectParam",
                            "messageType": "InjectParameterDataRequest",
                            "data": {
                                "parameterValues": [{
                                    "id": param_name,
                                    "value": default_val
                                }]
                            }
                        }
                        
                        response = await self.vts.request(request_data)
                        if response.get("messageType") == "InjectParameterDataResponse":
                            created_count += 1
                            logger.info(f"[PYVTS] Created parameter: {param_name}")
                        await asyncio.sleep(0.1)
                        
                except Exception as e:
                    logger.debug(f"[PYVTS] Could not create {param_name}: {e}")
            
            logger.info(f"[PYVTS] Created {created_count}/{len(joc_parameters)} Jo-C parameters")
            return created_count > 0
            
        except Exception as e:
            logger.error(f"[PYVTS] Failed to create Jo-C parameters: {e}")
            return False
    
    async def initialize_joc_parameters(self) -> bool:
        """Initialize Jo-C parameters using pyvts."""
        if not self.authenticated:
            return False
        
        try:
            # Define ONLY mapped parameters
            joc_parameters = [
                ("JoC_Annoyed", 0.0),        # Triggers annoyed.exp3 (0=off, 1=on)
                ("JoC_Happy", 0.0),          # Triggers happy.exp3 (0=off, 1=on)
                ("JoC_Smug", 0.0),           # Triggers smug.exp3 (0=off, 1=on)
                ("JoC_Surprised", 0.0),      # Triggers surprised.exp3 (0=off, 1=on)
                ("JoC_Thinking", 0.0),       # Triggers thinking.exp3 (0=off, 1=on)
                ("JoC_Glasses_Off", 0.0),    # Triggers glasses.exp3 (0=glasses on, 1=glasses off)
            ]
            
            set_count = 0
            
            # Set parameters to defaults
            for param_name, default_value in joc_parameters:
                try:
                    success = await self.set_parameter(param_name, default_value)
                    if success:
                        set_count += 1
                        logger.info(f"[PYVTS] Set {param_name} = {default_value}")
                    await asyncio.sleep(0.1)  # Small delay
                except Exception as e:
                    logger.debug(f"[PYVTS] Could not set {param_name}: {e}")
            
            logger.info(f"[PYVTS] Initialized {set_count}/{len(joc_parameters)} Jo-C parameters")
            return set_count > 0
            
        except Exception as e:
            logger.error(f"[PYVTS] Failed to initialize Jo-C parameters: {e}")
            return False
    
    def is_connected(self) -> bool:
        return self.connected
    
    def is_authenticated(self) -> bool:
        return self.authenticated
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get connection status for GUI compatibility."""
        return {
            "connected": self.connected,
            "authenticated": self.authenticated,
            "model_loaded": True,  # Assume model is loaded if connected
            "current_model_id": "pyvts_client",
            "parameter_count": 6,  # Custom JoC parameters
            "reconnect_attempts": 0
        }
    
    def stop(self):
        """Stop the connection."""
        self.running = False
        if self.loop:
            try:
                # Schedule disconnect in the event loop
                future = asyncio.run_coroutine_threadsafe(self.vts.close(), self.loop)
                future.result(timeout=2.0)
            except Exception as e:
                logger.debug(f"[PYVTS] Cleanup error: {e}")
        
        logger.info("[PYVTS] Connection stopped")
    
    async def create_joc_parameters(self) -> bool:
        """Create Jo-C custom parameters in VTuber Studio."""
        if not self.authenticated:
            return False
        
        try:
            # Define parameters with ranges matching VTuber Studio settings
            joc_parameters = [
                ("JoC_Annoyed", 0.0, 1.0, 0.0),        # Triggers annoyed.exp3 (0=off, 1=on)
                ("JoC_Happy", 0.0, 1.0, 0.0),          # Triggers happy.exp3 (0=off, 1=on)
                ("JoC_Smug", 0.0, 1.0, 0.0),           # Triggers smug.exp3 (0=off, 1=on)
                ("JoC_Surprised", 0.0, 1.0, 0.0),      # Triggers surprised.exp3 (0=off, 1=on)
                ("JoC_Thinking", 0.0, 1.0, 0.0),       # Triggers thinking.exp3 (0=off, 1=on)
                ("JoC_Glasses_Off", 0.0, 1.0, 0.0),    # Triggers glasses.exp3 (0=glasses on, 1=glasses off)
            ]
            
            created_count = 0
            
            for param_name, min_val, max_val, default_val in joc_parameters:
                try:
                    # Serialize requests to prevent recv conflicts
                    async with self.request_lock:
                        request_data = {
                            "apiName": "VTubeStudioPublicAPI",
                            "apiVersion": "1.0",
                            "requestID": "createParam",
                            "messageType": "ParameterCreationRequest",
                            "data": {
                                "parameterName": param_name,
                                "explanation": f"Jo-C AI Avatar parameter: {param_name}",
                                "min": min_val,
                                "max": max_val,
                                "defaultValue": default_val
                            }
                        }
                        
                        response = await self.vts.request(request_data)
                        
                        if response.get("data", {}).get("parameterName") == param_name:
                            created_count += 1
                            logger.info(f"[PYVTS] Created parameter: {param_name}")
                        
                        await asyncio.sleep(0.1)  # Small delay between creations
                        
                except Exception as e:
                    logger.debug(f"[PYVTS] Could not create {param_name}: {e}")
            
            logger.info(f"[PYVTS] Created {created_count}/{len(joc_parameters)} Jo-C parameters")
            return created_count > 0
            
        except Exception as e:
            logger.error(f"[PYVTS] Failed to create Jo-C parameters: {e}")
            return False
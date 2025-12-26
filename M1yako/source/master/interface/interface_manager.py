"""
M1yako Interface Manager
Handles various interfaces including live streaming, gaming, and chat
"""

import asyncio
import threading
from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass
import json
import time
from abc import ABC, abstractmethod


@dataclass
class InterfaceMessage:
    """Represents a message from any interface"""
    source: str  # Interface source (e.g., 'twitch', 'discord', 'game')
    user_id: str
    username: str
    content: str
    timestamp: float
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class ResponseMessage:
    """Represents a response to be sent back to an interface"""
    target_interface: str
    target_user: str
    content: str
    message_type: str = "text"  # text, emote, action, etc.
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseInterface(ABC):
    """Abstract base class for all interfaces"""
    
    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.active = False
        self.message_callback: Optional[Callable[[InterfaceMessage], None]] = None
    
    @abstractmethod
    async def connect(self):
        """Connect to the interface service"""
        pass
    
    @abstractmethod
    async def disconnect(self):
        """Disconnect from the interface service"""
        pass
    
    @abstractmethod
    async def send_message(self, message: ResponseMessage):
        """Send a message to the interface"""
        pass
    
    def register_message_callback(self, callback: Callable[[InterfaceMessage], None]):
        """Register a callback for incoming messages"""
        self.message_callback = callback


class TwitchInterface(BaseInterface):
    """Twitch live streaming interface"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("twitch", config)
        self.channel = config.get("channel", "")
        self.oauth_token = config.get("oauth_token", "")
        self.username = config.get("username", "")
        self.irc_server = config.get("irc_server", "irc.chat.twitch.tv")
        self.irc_port = config.get("irc_port", 6667)
    
    async def connect(self):
        """Connect to Twitch IRC"""
        print(f"Connecting to Twitch channel: {self.channel}")
        # In a real implementation, this would connect to Twitch IRC
        self.active = True
        # Start message listener in background
        asyncio.create_task(self._listen_for_messages())
    
    async def disconnect(self):
        """Disconnect from Twitch"""
        self.active = False
        print("Disconnected from Twitch")
    
    async def send_message(self, message: ResponseMessage):
        """Send a message to Twitch chat"""
        if self.active:
            print(f"[Twitch] -> {message.target_user}: {message.content}")
            # In real implementation, send via IRC
    
    async def _listen_for_messages(self):
        """Listen for incoming messages from Twitch"""
        # Simulate receiving messages
        await asyncio.sleep(2)
        if self.active and self.message_callback:
            msg = InterfaceMessage(
                source="twitch",
                user_id="user123",
                username="twitch_user",
                content="Hello M1yako!",
                timestamp=time.time()
            )
            self.message_callback(msg)


class DiscordInterface(BaseInterface):
    """Discord chat interface"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("discord", config)
        self.bot_token = config.get("bot_token", "")
        self.guild_id = config.get("guild_id", "")
        self.channels = config.get("channels", [])
    
    async def connect(self):
        """Connect to Discord API"""
        print(f"Connecting to Discord server: {self.guild_id}")
        self.active = True
        # Start message listener in background
        asyncio.create_task(self._listen_for_messages())
    
    async def disconnect(self):
        """Disconnect from Discord"""
        self.active = False
        print("Disconnected from Discord")
    
    async def send_message(self, message: ResponseMessage):
        """Send a message to Discord"""
        if self.active:
            print(f"[Discord] -> {message.target_user}: {message.content}")
            # In real implementation, send via Discord API
    
    async def _listen_for_messages(self):
        """Listen for incoming messages from Discord"""
        # Simulate receiving messages
        await asyncio.sleep(3)
        if self.active and self.message_callback:
            msg = InterfaceMessage(
                source="discord",
                user_id="discord_user_456",
                username="DiscordUser",
                content="Hey there! How are you doing?",
                timestamp=time.time()
            )
            self.message_callback(msg)


class GameInterface(BaseInterface):
    """Game integration interface"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__("game", config)
        self.engine = config.get("engine", "unity")
        self.connection_type = config.get("connection_type", "websocket")
        self.host = config.get("host", "localhost")
        self.port = config.get("port", 8080)
    
    async def connect(self):
        """Connect to game engine"""
        print(f"Connecting to game engine: {self.engine} at {self.host}:{self.port}")
        self.active = True
        # Start message listener in background
        asyncio.create_task(self._listen_for_game_events())
    
    async def disconnect(self):
        """Disconnect from game engine"""
        self.active = False
        print("Disconnected from game engine")
    
    async def send_message(self, message: ResponseMessage):
        """Send a message to the game"""
        if self.active:
            print(f"[Game] -> Event: {message.content}")
            # In real implementation, send to game engine
    
    async def _listen_for_game_events(self):
        """Listen for game events and messages"""
        # Simulate receiving game events
        await asyncio.sleep(4)
        if self.active and self.message_callback:
            msg = InterfaceMessage(
                source="game",
                user_id="player_789",
                username="GamePlayer",
                content="Player entered the room",
                timestamp=time.time(),
                metadata={"event_type": "player_enter", "location": "living_room"}
            )
            self.message_callback(msg)


class InterfaceManager:
    """Main interface manager that handles all interfaces"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.interfaces: Dict[str, BaseInterface] = {}
        self.message_queue = asyncio.Queue()
        self.response_queue = asyncio.Queue()
        self.active = False
        self.ai_callback: Optional[Callable[[InterfaceMessage], ResponseMessage]] = None
        
    def register_interface(self, interface: BaseInterface):
        """Register a new interface"""
        self.interfaces[interface.name] = interface
        interface.register_message_callback(self._handle_incoming_message)
    
    def register_ai_callback(self, callback: Callable[[InterfaceMessage], ResponseMessage]):
        """Register callback to process messages with AI"""
        self.ai_callback = callback
    
    async def _handle_incoming_message(self, message: InterfaceMessage):
        """Handle incoming message from any interface"""
        print(f"Received message from {message.source}: {message.username} - {message.content}")
        await self.message_queue.put(message)
        
        # Process with AI if available
        if self.ai_callback:
            response = self.ai_callback(message)
            if response:
                await self.response_queue.put(response)
    
    async def _process_responses(self):
        """Process responses and send them to appropriate interfaces"""
        while self.active:
            try:
                response = await self.response_queue.get(timeout=1)
                interface = self.interfaces.get(response.target_interface)
                if interface and interface.active:
                    await interface.send_message(response)
                self.response_queue.task_done()
            except asyncio.TimeoutError:
                continue
    
    async def start_all_interfaces(self):
        """Start all registered interfaces"""
        self.active = True
        print("Starting all interfaces...")
        
        # Start all interfaces
        start_tasks = []
        for interface in self.interfaces.values():
            start_tasks.append(interface.connect())
        
        await asyncio.gather(*start_tasks)
        
        # Start response processor
        asyncio.create_task(self._process_responses())
        
        print("All interfaces started successfully")
    
    async def stop_all_interfaces(self):
        """Stop all registered interfaces"""
        self.active = False
        print("Stopping all interfaces...")
        
        stop_tasks = []
        for interface in self.interfaces.values():
            stop_tasks.append(interface.disconnect())
        
        await asyncio.gather(*stop_tasks)
        print("All interfaces stopped")
    
    def get_interface_status(self) -> Dict[str, bool]:
        """Get status of all interfaces"""
        return {name: interface.active for name, interface in self.interfaces.items()}


# Example usage
async def main():
    # Example AI callback function
    def ai_process_message(message: InterfaceMessage) -> Optional[ResponseMessage]:
        print(f"AI processing: {message.content}")
        # Simple echo response for demonstration
        return ResponseMessage(
            target_interface=message.source,
            target_user=message.username,
            content=f"Thanks for your message: {message.content}",
            message_type="text"
        )
    
    # Initialize interface manager
    config = {
        "twitch": {
            "channel": "m1yako_channel",
            "username": "m1yako_bot",
            "oauth_token": "fake_token"
        },
        "discord": {
            "bot_token": "fake_discord_token",
            "guild_id": "123456789",
            "channels": ["general", "ai-chat"]
        },
        "game": {
            "engine": "unity",
            "host": "localhost",
            "port": 8080
        }
    }
    
    manager = InterfaceManager(config)
    
    # Register interfaces
    manager.register_interface(TwitchInterface(config["twitch"]))
    manager.register_interface(DiscordInterface(config["discord"]))
    manager.register_interface(GameInterface(config["game"]))
    
    # Register AI callback
    manager.register_ai_callback(ai_process_message)
    
    # Start all interfaces
    await manager.start_all_interfaces()
    
    # Let it run for a while to demonstrate
    await asyncio.sleep(10)
    
    # Stop all interfaces
    await manager.stop_all_interfaces()


if __name__ == "__main__":
    asyncio.run(main())
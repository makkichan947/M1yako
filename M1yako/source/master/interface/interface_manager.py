"""
M1yako Interface Manager
仅保留文本聊天接口（例如 Discord/Telegram/自定义聊天服务）。
"""

import asyncio
import inspect
import time
from typing import Dict, Any, Callable, Optional, Awaitable
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class InterfaceMessage:
    """来自聊天接口的入站消息"""
    source: str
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
    """发送回聊天接口的响应消息"""
    target_interface: str
    target_user: str
    content: str
    message_type: str = "text"
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseInterface(ABC):
    """所有聊天接口的抽象基类"""

    def __init__(self, name: str, config: Dict[str, Any]):
        self.name = name
        self.config = config
        self.active = False
        self.message_callback: Optional[Callable[[InterfaceMessage], Optional[Awaitable[None]]]] = None

    @abstractmethod
    async def connect(self):
        pass

    @abstractmethod
    async def disconnect(self):
        pass

    @abstractmethod
    async def send_message(self, message: ResponseMessage):
        pass

    def register_message_callback(self, callback: Callable[[InterfaceMessage], Optional[Awaitable[None]]]):
        self.message_callback = callback

    async def _emit_message(self, message: InterfaceMessage):
        """统一处理 callback，兼容同步/异步回调。"""
        if not self.message_callback:
            return
        result = self.message_callback(message)
        if inspect.isawaitable(result):
            await result


class ChatInterface(BaseInterface):
    """通用文本聊天接口（示例实现）"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("chat", config)
        self.platform = config.get("platform", "local")
        self.channel = config.get("channel", "general")

    async def connect(self):
        print(f"Connecting to chat platform={self.platform}, channel={self.channel}")
        self.active = True
        asyncio.create_task(self._listen_for_messages())

    async def disconnect(self):
        self.active = False
        print("Disconnected from chat interface")

    async def send_message(self, message: ResponseMessage):
        if self.active:
            print(f"[Chat:{self.platform}] -> {message.target_user}: {message.content}")

    async def _listen_for_messages(self):
        """示例消息监听（真实项目中请替换为平台 SDK 事件）"""
        await asyncio.sleep(1)
        if self.active:
            msg = InterfaceMessage(
                source="chat",
                user_id="demo_user",
                username="DemoUser",
                content="你好，M1yako！",
                timestamp=time.time(),
                metadata={"platform": self.platform, "channel": self.channel}
            )
            await self._emit_message(msg)


class InterfaceManager:
    """仅管理聊天接口"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.interfaces: Dict[str, BaseInterface] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.response_queue: asyncio.Queue = asyncio.Queue()
        self.active = False
        self.ai_callback: Optional[Callable[[InterfaceMessage], Optional[ResponseMessage]]] = None

    def register_interface(self, interface: BaseInterface):
        self.interfaces[interface.name] = interface
        interface.register_message_callback(self._handle_incoming_message)

    def register_ai_callback(self, callback: Callable[[InterfaceMessage], Optional[ResponseMessage]]):
        self.ai_callback = callback

    async def _handle_incoming_message(self, message: InterfaceMessage):
        print(f"Received chat message: {message.username} - {message.content}")
        await self.message_queue.put(message)

        if self.ai_callback:
            response = self.ai_callback(message)
            if response:
                await self.response_queue.put(response)

    async def _process_responses(self):
        while self.active:
            response = await self.response_queue.get()
            interface = self.interfaces.get(response.target_interface)
            if interface and interface.active:
                await interface.send_message(response)
            self.response_queue.task_done()

    async def start_all_interfaces(self):
        self.active = True
        print("Starting chat interfaces...")
        await asyncio.gather(*(interface.connect() for interface in self.interfaces.values()))
        asyncio.create_task(self._process_responses())
        print("Chat interfaces started")

    async def stop_all_interfaces(self):
        self.active = False
        print("Stopping chat interfaces...")
        await asyncio.gather(*(interface.disconnect() for interface in self.interfaces.values()))
        print("Chat interfaces stopped")

    def get_interface_status(self) -> Dict[str, bool]:
        return {name: interface.active for name, interface in self.interfaces.items()}

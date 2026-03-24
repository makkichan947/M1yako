"""
M1yako Main Core
整合组件：LLM、记忆系统、聊天接口与过滤器。
"""

import asyncio
import json
import threading
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass

from core.llm_engine import LLMEngine
from memory.memory_system import MultiThreadedMemoryManager
from interface.interface_manager import InterfaceManager, InterfaceMessage, ResponseMessage, ChatInterface
from suite.filter_suite import FilterSuite


@dataclass
class M1yakoConfig:
    """M1yako 配置结构"""
    neural_network: Dict[str, Any]
    llm: Dict[str, Any]
    memory: Dict[str, Any]
    interfaces: Dict[str, Any]
    filters: Dict[str, Any]
    response_filters: Dict[str, Any]
    performance: Dict[str, Any]


class M1yako:
    """M1yako 主系统：仅保留聊天接口。"""

    def __init__(self, config_path: str = "config/main.json"):
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)

        self.config = M1yakoConfig(
            neural_network=config_data.get('neural_network', {}),
            llm=config_data.get('llm', {}),
            memory=config_data.get('memory_system', {}),
            interfaces=config_data.get('interfaces', {}),
            filters=config_data.get('content_filters', {}),
            response_filters=config_data.get('response_filters', {}),
            performance=config_data.get('performance', {})
        )

        self.llm_engine: Optional[LLMEngine] = None
        self.memory_manager: Optional[MultiThreadedMemoryManager] = None
        self.interface_manager: Optional[InterfaceManager] = None
        self.filter_suite: Optional[FilterSuite] = None

        self.running = False
        self.processing_lock = threading.Lock()

        self._initialize_components()

    def _initialize_components(self):
        print("Initializing M1yako components...")

        self.llm_engine = LLMEngine({"llm": self.config.llm})
        print("LLM engine initialized")

        short_capacity = self.config.memory.get('short_term', {}).get('capacity', 1000)
        long_capacity = self.config.memory.get('long_term', {}).get('capacity', 100000)
        self.memory_manager = MultiThreadedMemoryManager(
            short_term_capacity=short_capacity,
            long_term_capacity=long_capacity
        )
        print("Memory manager initialized")

        filter_config = {
            "content_filters": self.config.filters,
            "response_filters": self.config.response_filters
        }
        self.filter_suite = FilterSuite(filter_config)
        print("Filter suite initialized")

        self.interface_manager = InterfaceManager(self.config.interfaces)
        print("Interface manager initialized")
        print("All components initialized successfully!")

    def process_message(self, message: InterfaceMessage) -> Optional[ResponseMessage]:
        """处理入站消息并生成回复"""
        with self.processing_lock:
            filter_result = self.filter_suite.apply_filters(
                message.content,
                context={"source": message.source, "user": message.username}
            )
            if not filter_result["allowed"]:
                return None

            safe_input = filter_result["final_content"]

            memory_id = self.memory_manager.store_memory(
                content=safe_input,
                importance=2.0,
                context={
                    "source": message.source,
                    "user": message.username,
                    "timestamp": message.timestamp
                },
                tags=["input", message.source, message.username]
            )

            relevant_memories = self.memory_manager.retrieve_by_context(
                {"source": message.source, "user": message.username},
                top_k=5
            )

            context_str = self._build_context(message.username, relevant_memories)
            response_content = self.llm_engine.generate(user_input=safe_input, context_text=context_str)

            response_filter_result = self.filter_suite.apply_filters(
                response_content,
                context={"target_user": message.username, "source": message.source, "tone": "friendly"}
            )
            if not response_filter_result["allowed"]:
                return None

            final_response = response_filter_result["final_content"]

            self.memory_manager.store_memory(
                content=final_response,
                importance=1.5,
                context={
                    "source": "m1yako",
                    "target_user": message.username,
                    "original_message_id": memory_id
                },
                tags=["output", "response", message.username]
            )

            return ResponseMessage(
                target_interface=message.source,
                target_user=message.username,
                content=final_response,
                message_type="text"
            )

    def _build_context(self, username: str, relevant_memories: list) -> str:
        context_parts = [f"用户={username}"]
        for memory in relevant_memories:
            context_parts.append(f"历史记忆={memory.content}")
        return " | ".join(context_parts)

    def register_interfaces(self):
        """仅注册聊天接口"""
        self.interface_manager.register_ai_callback(self.process_message)

        chat_enabled = self.interface_manager.config.get("chat", {}).get("enabled", True)
        if chat_enabled:
            chat_config = self.interface_manager.config.get("chat", {})
            self.interface_manager.register_interface(ChatInterface(chat_config))

    async def start(self):
        self.running = True
        self.register_interfaces()
        await self.interface_manager.start_all_interfaces()

        try:
            while self.running:
                await asyncio.sleep(1)
                if time.time() % 300 < 1:
                    self._perform_maintenance()
        except KeyboardInterrupt:
            await self.stop()

    async def stop(self):
        self.running = False
        await self.interface_manager.stop_all_interfaces()
        self.memory_manager.shutdown()

    def _perform_maintenance(self):
        print("Maintenance report")
        print("Memory stats:", self.memory_manager.get_memory_stats())
        print("Filter stats:", self.filter_suite.get_filter_stats())
        print("Interface status:", self.interface_manager.get_interface_status())

    def get_system_status(self) -> Dict[str, Any]:
        return {
            "running": self.running,
            "llm_provider": self.llm_engine.provider,
            "memory_stats": self.memory_manager.get_memory_stats(),
            "filter_stats": self.filter_suite.get_filter_stats(),
            "interface_status": self.interface_manager.get_interface_status(),
            "components_initialized": {
                "llm_engine": self.llm_engine is not None,
                "memory_manager": self.memory_manager is not None,
                "interface_manager": self.interface_manager is not None,
                "filter_suite": self.filter_suite is not None
            }
        }


async def main():
    m1yako = M1yako(config_path="config/main.json")
    status = m1yako.get_system_status()
    print("Initial system status:", status)


if __name__ == "__main__":
    asyncio.run(main())

"""
M1yako Main Core
Integrates all components: neural network, memory system, interfaces, and filters
"""

import asyncio
import json
import threading
import time
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'core'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'memory'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'interface'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'suite'))

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'core'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'memory'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'interface'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'suite'))

from core.neural_network import M1yakoCore
from memory.memory_system import MultiThreadedMemoryManager, MemoryEntry
from interface.interface_manager import InterfaceManager, InterfaceMessage, ResponseMessage
from suite.filter_suite import FilterSuite


@dataclass
class M1yakoConfig:
    """Configuration for M1yako system"""
    neural_network: Dict[str, Any]
    memory: Dict[str, Any]
    interfaces: Dict[str, Any]
    filters: Dict[str, Any]
    performance: Dict[str, Any]


class M1yako:
    """Main M1yako AI system that integrates all components"""
    
    def __init__(self, config_path: str = "../config/main.json"):
        # Load configuration
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        self.config = M1yakoConfig(
            neural_network=config_data.get('neural_network', {}),
            memory=config_data.get('memory_system', {}),
            interfaces=config_data.get('interfaces', {}),
            filters=config_data.get('content_filters', {}),
            performance=config_data.get('performance', {})
        )
        
        # Initialize core components
        self.neural_network = None
        self.memory_manager = None
        self.interface_manager = None
        self.filter_suite = None
        
        # Initialize components
        self._initialize_components()
        
        # Internal state
        self.running = False
        self.processing_lock = threading.Lock()
        
    def _initialize_components(self):
        """Initialize all M1yako components"""
        print("Initializing M1yako components...")
        
        # Initialize neural network
        vocab_size = self.config.neural_network.get('vocab_size', 30000)
        d_model = self.config.neural_network.get('d_model', 512)
        num_heads = self.config.neural_network.get('num_heads', 8)
        num_layers = self.config.neural_network.get('num_layers', 6)
        d_ff = self.config.neural_network.get('d_ff', 2048)
        
        self.neural_network = M1yakoCore(
            vocab_size=vocab_size,
            d_model=d_model,
            num_heads=num_heads,
            num_layers=num_layers,
            d_ff=d_ff
        )
        print("Neural network initialized")
        
        # Initialize memory manager
        short_capacity = self.config.memory.get('short_term', {}).get('capacity', 1000)
        long_capacity = self.config.memory.get('long_term', {}).get('capacity', 100000)
        
        self.memory_manager = MultiThreadedMemoryManager(
            short_term_capacity=short_capacity,
            long_term_capacity=long_capacity
        )
        print("Memory manager initialized")
        
        # Initialize filter suite
        filter_config = {
            "content_filters": self.config.filters,
            "response_filters": self.config.get('response_filters', {})
        }
        self.filter_suite = FilterSuite(filter_config)
        print("Filter suite initialized")
        
        # Initialize interface manager
        self.interface_manager = InterfaceManager(self.config.interfaces)
        print("Interface manager initialized")
        
        print("All components initialized successfully!")
    
    def process_message(self, message: InterfaceMessage) -> Optional[ResponseMessage]:
        """Process an incoming message and generate a response"""
        with self.processing_lock:
            print(f"Processing message: {message.content}")
            
            # Step 1: Apply filters to incoming message
            filter_result = self.filter_suite.apply_filters(
                message.content, 
                context={"source": message.source, "user": message.username}
            )
            
            if not filter_result["allowed"]:
                print(f"Message blocked by filters: {filter_result['filter_results']}")
                return None
            
            # Step 2: Store the incoming message in memory
            memory_id = self.memory_manager.store_memory(
                content=message.content,
                importance=2.0,  # Default importance for user messages
                context={
                    "source": message.source,
                    "user": message.username,
                    "timestamp": message.timestamp
                },
                tags=["input", message.source, message.username]
            )
            
            # Step 3: Retrieve relevant memories based on context
            relevant_memories = self.memory_manager.retrieve_by_context(
                {"source": message.source, "user": message.username},
                top_k=5
            )
            
            # Step 4: Prepare context for neural network
            context_str = self._build_context(message, relevant_memories)
            
            # Step 5: Generate response using neural network
            # In a real implementation, this would involve actual neural processing
            response_content = self._generate_response(context_str)
            
            # Step 6: Apply response filters
            response_filter_result = self.filter_suite.apply_filters(
                response_content,
                context={"target_user": message.username, "source": message.source}
            )
            
            if not response_filter_result["allowed"]:
                print(f"Response blocked by filters: {response_filter_result['filter_results']}")
                return None
            
            final_response = response_filter_result["final_content"]
            
            # Step 7: Store the response in memory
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
            
            # Step 8: Create response message
            response_msg = ResponseMessage(
                target_interface=message.source,
                target_user=message.username,
                content=final_response,
                message_type="text"
            )
            
            return response_msg
    
    def _build_context(self, message: InterfaceMessage, relevant_memories: list) -> str:
        """Build context string for neural network processing"""
        context_parts = []
        
        # Add relevant memories
        for memory in relevant_memories:
            context_parts.append(f"Previous interaction: {memory.content}")
        
        # Add current message
        context_parts.append(f"Current message: {message.content}")
        
        # Add user context
        context_parts.append(f"User: {message.username}")
        context_parts.append(f"Source: {message.source}")
        
        return " | ".join(context_parts)
    
    def _generate_response(self, context: str) -> str:
        """Generate response using neural network (simplified implementation)"""
        # In a real implementation, this would involve actual neural network inference
        # For now, we'll simulate a response based on context
        
        # Simple rule-based response generation for demonstration
        if "hello" in context.lower() or "hi" in context.lower():
            return f"Hello {context.split()[-1]}! Nice to meet you. How can I help you today?"
        elif "how are you" in context.lower():
            return "I'm doing well, thank you for asking! How can I assist you?"
        elif "help" in context.lower():
            return "I'm here to help! You can ask me questions, have a conversation, or interact in various ways."
        elif "bye" in context.lower() or "goodbye" in context.lower():
            return "Goodbye! Feel free to come back anytime you'd like to chat!"
        else:
            # Default response that incorporates some context
            user_parts = [part for part in context.split() if "@" in part or "user" in part.lower()]
            user = user_parts[0] if user_parts else "friend"
            return f"Thanks for your message, {user}. That's interesting! Tell me more about that."
    
    def register_interfaces(self):
        """Register all configured interfaces"""
        print("Registering interfaces...")
        
        # Register AI callback
        self.interface_manager.register_ai_callback(self.process_message)
        
        # Register interfaces based on configuration
        if self.interface_manager.config.get("live_streaming", {}).get("enabled", False):
            # Add live streaming interfaces (Twitch, YouTube, etc.)
            from .interface.interface_manager import TwitchInterface
            twitch_config = self.interface_manager.config.get("twitch", {})
            if twitch_config:
                self.interface_manager.register_interface(TwitchInterface(twitch_config))
        
        if self.interface_manager.config.get("text_chat", {}).get("enabled", False):
            # Add text chat interfaces (Discord, etc.)
            from .interface.interface_manager import DiscordInterface
            discord_config = self.interface_manager.config.get("discord", {})
            if discord_config:
                self.interface_manager.register_interface(DiscordInterface(discord_config))
        
        if self.interface_manager.config.get("game_integration", {}).get("enabled", False):
            # Add game interfaces
            from .interface.interface_manager import GameInterface
            game_config = self.interface_manager.config.get("game", {})
            if game_config:
                self.interface_manager.register_interface(GameInterface(game_config))
    
    async def start(self):
        """Start the M1yako system"""
        print("Starting M1yako system...")
        self.running = True
        
        # Register interfaces
        self.register_interfaces()
        
        # Start all interfaces
        await self.interface_manager.start_all_interfaces()
        
        print("M1yako system is now running!")
        
        # Keep the system running
        try:
            while self.running:
                await asyncio.sleep(1)
                
                # Perform periodic maintenance
                if time.time() % 300 < 1:  # Every 5 minutes
                    self._perform_maintenance()
        
        except KeyboardInterrupt:
            print("\nShutting down M1yako...")
            await self.stop()
    
    async def stop(self):
        """Stop the M1yako system"""
        print("Stopping M1yako system...")
        self.running = False
        
        # Stop interfaces
        await self.interface_manager.stop_all_interfaces()
        
        # Shutdown memory manager
        self.memory_manager.shutdown()
        
        print("M1yako system stopped.")
    
    def _perform_maintenance(self):
        """Perform periodic system maintenance"""
        print("Performing system maintenance...")
        
        # Get memory statistics
        memory_stats = self.memory_manager.get_memory_stats()
        print(f"Memory stats: {memory_stats}")
        
        # Get filter statistics
        filter_stats = self.filter_suite.get_filter_stats()
        print(f"Filter stats: {filter_stats}")
        
        # Get interface status
        interface_status = self.interface_manager.get_interface_status()
        print(f"Interface status: {interface_status}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            "running": self.running,
            "memory_stats": self.memory_manager.get_memory_stats(),
            "filter_stats": self.filter_suite.get_filter_stats(),
            "interface_status": self.interface_manager.get_interface_status(),
            "components_initialized": {
                "neural_network": self.neural_network is not None,
                "memory_manager": self.memory_manager is not None,
                "interface_manager": self.interface_manager is not None,
                "filter_suite": self.filter_suite is not None
            }
        }


# Example usage
async def main():
    # Initialize M1yako
    m1yako = M1yako()
    
    # Print initial system status
    status = m1yako.get_system_status()
    print("Initial system status:", status)
    
    # Start the system
    # Note: In a real scenario, this would run indefinitely
    # For this example, we'll just show the startup process
    print("\nSystem initialization complete!")
    print("M1yako is ready to process messages and interact through various interfaces.")


if __name__ == "__main__":
    asyncio.run(main())
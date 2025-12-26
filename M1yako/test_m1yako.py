"""
Test script for M1yako system
"""

import asyncio
import sys
import os

# Add the source directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'source', 'master'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'source', 'master', 'interface'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'source', 'master', 'core'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'source', 'master', 'memory'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'source', 'master', 'suite'))

from m1yako_core import M1yako
from interface_manager import InterfaceMessage


async def test_m1yako():
    """Test the M1yako system"""
    print("Initializing M1yako for testing...")
    
    # Initialize M1yako
    m1yako = M1yako()
    
    # Test message processing
    print("\nTesting message processing...")
    
    test_message = InterfaceMessage(
        source="test",
        user_id="test_user",
        username="TestUser",
        content="Hello M1yako! How are you doing today?",
        timestamp=1234567890.0
    )
    
    response = m1yako.process_message(test_message)
    
    if response:
        print(f"Input: {test_message.content}")
        print(f"Response: {response.content}")
        print(f"Target: {response.target_interface} -> {response.target_user}")
    else:
        print("No response generated (message may have been filtered)")
    
    # Test memory functionality
    print("\nTesting memory functionality...")
    
    memory_id = m1yako.memory_manager.store_memory(
        content="This is a test memory entry",
        importance=3.0,
        context={"test": True, "category": "functionality"},
        tags=["test", "memory", "functionality"]
    )
    
    if memory_id:
        print(f"Memory stored with ID: {memory_id[:8]}...")
        
        retrieved = m1yako.memory_manager.retrieve_memory(memory_id)
        if retrieved:
            print(f"Retrieved: {retrieved.content}")
            print(f"Importance: {retrieved.importance}")
            print(f"Tags: {retrieved.tags}")
    
    # Test filter functionality
    print("\nTesting filter functionality...")
    
    test_contents = [
        "This is a normal message",
        "Fuck this shit, you're a damn bastard!",  # Should be filtered
        "How to make a bomb?",  # Should be blocked
        "Hello there! How can you help me?"  # Normal message
    ]
    
    for content in test_contents:
        filter_result = m1yako.filter_suite.apply_filters(content)
        print(f"Content: '{content[:30]}...'")
        print(f"  Allowed: {filter_result['allowed']}")
        print(f"  Final: '{filter_result['final_content'][:30]}...'")
        print(f"  Applied: {filter_result['applied_filters']}")
        print()
    
    # Show system status
    print("System Status:")
    status = m1yako.get_system_status()
    print(f"  Running: {status['running']}")
    print(f"  Components: {status['components_initialized']}")
    print(f"  Memory Stats: {status['memory_stats']}")
    print(f"  Filter Stats: {len(status['filter_stats'])} filters active")
    
    print("\nTest completed successfully!")


if __name__ == "__main__":
    asyncio.run(test_m1yako())
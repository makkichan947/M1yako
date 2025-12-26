"""
M1yako Memory System
Efficient multi-threaded memory storage and retrieval system
Mimicking human brain information processing
"""

import threading
import time
import json
import pickle
import numpy as np
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from datetime import datetime, timedelta
import heapq
from collections import defaultdict
import queue


@dataclass
class MemoryEntry:
    """Represents a single memory entry with metadata"""
    id: str
    content: Any
    timestamp: datetime
    importance: float = 1.0
    context: Dict[str, Any] = None
    tags: List[str] = None
    embedding: Optional[np.ndarray] = None
    access_count: int = 0
    last_accessed: datetime = None
    
    def __post_init__(self):
        if self.context is None:
            self.context = {}
        if self.tags is None:
            self.tags = []
        if self.last_accessed is None:
            self.last_accessed = self.timestamp


class MemoryStorage:
    """Thread-safe memory storage with multiple memory types"""
    
    def __init__(self, short_term_capacity: int = 1000, long_term_capacity: int = 100000):
        self.short_term_memory = {}  # Dictionary for quick access
        self.short_term_queue = []   # Priority queue for expiration
        self.long_term_memory = {}   # Dictionary for permanent storage
        self.short_term_capacity = short_term_capacity
        self.long_term_capacity = long_term_capacity
        
        # Thread safety
        self.lock = threading.RLock()
        
        # Memory statistics
        self.stats = {
            'total_accesses': 0,
            'hits': 0,
            'misses': 0,
            'short_term_count': 0,
            'long_term_count': 0
        }
        
    def store_short_term(self, entry: MemoryEntry) -> bool:
        """Store an entry in short-term memory"""
        with self.lock:
            # Check if we need to make space
            if len(self.short_term_memory) >= self.short_term_capacity:
                self._cleanup_short_term()
            
            self.short_term_memory[entry.id] = entry
            # Add to priority queue based on importance and recency
            priority = -(entry.importance * (time.time() - entry.timestamp.timestamp()))
            heapq.heappush(self.short_term_queue, (priority, entry.id))
            self.stats['short_term_count'] += 1
            return True
    
    def store_long_term(self, entry: MemoryEntry) -> bool:
        """Store an entry in long-term memory"""
        with self.lock:
            # Check capacity
            if len(self.long_term_memory) >= self.long_term_capacity:
                # Implement forgetting mechanism based on importance
                self._cleanup_long_term()
            
            self.long_term_memory[entry.id] = entry
            self.stats['long_term_count'] += 1
            return True
    
    def retrieve(self, memory_id: str) -> Optional[MemoryEntry]:
        """Retrieve a memory by ID from both short and long term storage"""
        with self.lock:
            self.stats['total_accesses'] += 1
            
            # Check short-term memory first
            if memory_id in self.short_term_memory:
                entry = self.short_term_memory[memory_id]
                entry.access_count += 1
                entry.last_accessed = datetime.now()
                self.stats['hits'] += 1
                return entry
            
            # Check long-term memory
            if memory_id in self.long_term_memory:
                entry = self.long_term_memory[memory_id]
                entry.access_count += 1
                entry.last_accessed = datetime.now()
                self.stats['hits'] += 1
                return entry
            
            self.stats['misses'] += 1
            return None
    
    def search_by_content(self, query: str, top_k: int = 10) -> List[MemoryEntry]:
        """Search memories by content similarity (simplified implementation)"""
        with self.lock:
            results = []
            
            # Search in short-term memory
            for entry in self.short_term_memory.values():
                if query.lower() in str(entry.content).lower():
                    results.append(entry)
            
            # Search in long-term memory
            for entry in self.long_term_memory.values():
                if query.lower() in str(entry.content).lower():
                    results.append(entry)
            
            # Sort by importance and recency
            results.sort(key=lambda x: x.importance * (datetime.now() - x.timestamp).total_seconds(), reverse=True)
            return results[:top_k]
    
    def _cleanup_short_term(self):
        """Remove least important/relevant short-term memories"""
        if not self.short_term_queue:
            return
            
        # Remove the least important items
        while len(self.short_term_memory) >= self.short_term_capacity and self.short_term_queue:
            _, oldest_id = heapq.heappop(self.short_term_queue)
            if oldest_id in self.short_term_memory:
                del self.short_term_memory[oldest_id]
                self.stats['short_term_count'] -= 1
    
    def _cleanup_long_term(self):
        """Remove least important long-term memories based on importance and age"""
        if not self.long_term_memory:
            return
            
        # Convert to list and sort by importance * age factor
        entries = list(self.long_term_memory.items())
        entries.sort(key=lambda x: x[1].importance * (datetime.now() - x[1].timestamp).total_seconds())
        
        # Remove the bottom 10% of memories
        remove_count = max(1, len(entries) // 10)
        for i in range(min(remove_count, len(entries))):
            del self.long_term_memory[entries[i][0]]
            self.stats['long_term_count'] -= 1


class BrainLikeRetrieval:
    """Implements brain-like information retrieval patterns"""
    
    def __init__(self, memory_storage: MemoryStorage):
        self.memory_storage = memory_storage
        self.associative_network = defaultdict(list)  # Maps tags/keywords to related memories
        self.context_map = {}  # Maps contexts to related memories
        
    def associate_memory(self, memory_id: str, related_memory_ids: List[str]):
        """Create associations between related memories"""
        with self.memory_storage.lock:
            for related_id in related_memory_ids:
                if related_id not in self.associative_network[memory_id]:
                    self.associative_network[memory_id].append(related_id)
                if memory_id not in self.associative_network[related_id]:
                    self.associative_network[related_id].append(memory_id)
    
    def retrieve_by_association(self, seed_memory_id: str, depth: int = 2) -> List[MemoryEntry]:
        """Retrieve memories through associative pathways (like human recall)"""
        with self.memory_storage.lock:
            result_set = set()
            to_explore = [seed_memory_id]
            explored = set()
            
            for _ in range(depth):
                next_level = []
                for memory_id in to_explore:
                    if memory_id in explored:
                        continue
                    explored.add(memory_id)
                    
                    memory_entry = self.memory_storage.retrieve(memory_id)
                    if memory_entry:
                        result_set.add(memory_entry)
                        
                        # Add associated memories for next level exploration
                        for assoc_id in self.associative_network.get(memory_id, []):
                            if assoc_id not in explored:
                                next_level.append(assoc_id)
                
                to_explore = next_level
            
            return list(result_set)
    
    def retrieve_by_context(self, context: Dict[str, Any], top_k: int = 10) -> List[MemoryEntry]:
        """Retrieve memories based on context similarity"""
        with self.memory_storage.lock:
            results = []
            
            # Search through all memories for context matches
            for entry in list(self.memory_storage.short_term_memory.values()) + list(self.memory_storage.long_term_memory.values()):
                context_score = self._calculate_context_similarity(entry.context, context)
                if context_score > 0.5:  # Threshold for relevance
                    results.append((entry, context_score))
            
            # Sort by context similarity and importance
            results.sort(key=lambda x: x[1] * x[0].importance, reverse=True)
            return [entry for entry, score in results[:top_k]]
    
    def _calculate_context_similarity(self, context1: Dict[str, Any], context2: Dict[str, Any]) -> float:
        """Calculate similarity between two context dictionaries"""
        if not context1 or not context2:
            return 0.0
        
        common_keys = set(context1.keys()) & set(context2.keys())
        if not common_keys:
            return 0.0
        
        similarity = 0.0
        for key in common_keys:
            val1, val2 = context1[key], context2[key]
            if val1 == val2:
                similarity += 1.0
            elif isinstance(val1, str) and isinstance(val2, str):
                # Simple string similarity
                if val1.lower() in val2.lower() or val2.lower() in val1.lower():
                    similarity += 0.5
        
        return similarity / len(common_keys)


class MultiThreadedMemoryManager:
    """Main memory management system with multi-threading support"""
    
    def __init__(self, short_term_capacity: int = 1000, long_term_capacity: int = 100000):
        self.storage = MemoryStorage(short_term_capacity, long_term_capacity)
        self.retrieval = BrainLikeRetrieval(self.storage)
        
        # Thread pool for background tasks
        self.background_workers = []
        self.task_queue = queue.Queue()
        self.running = True
        
        # Start background threads
        self._start_background_workers()
        
    def _start_background_workers(self, num_workers: int = 2):
        """Start background worker threads for memory management"""
        for i in range(num_workers):
            worker = threading.Thread(target=self._background_worker, args=(i,))
            worker.daemon = True
            worker.start()
            self.background_workers.append(worker)
    
    def _background_worker(self, worker_id: int):
        """Background worker for memory management tasks"""
        while self.running:
            try:
                task = self.task_queue.get(timeout=1)
                if task is None:  # Shutdown signal
                    break
                
                task_type, data = task
                if task_type == 'consolidate':
                    self._consolidate_memory(data)
                elif task_type == 'cleanup':
                    self._cleanup_memory()
                
                self.task_queue.task_done()
            except queue.Empty:
                continue
    
    def store_memory(self, content: Any, importance: float = 1.0, context: Dict[str, Any] = None, 
                     tags: List[str] = None, memory_type: str = 'auto') -> str:
        """Store a new memory with automatic type selection"""
        import uuid
        memory_id = str(uuid.uuid4())
        
        entry = MemoryEntry(
            id=memory_id,
            content=content,
            timestamp=datetime.now(),
            importance=importance,
            context=context or {},
            tags=tags or [],
            access_count=0
        )
        
        if memory_type == 'short' or (memory_type == 'auto' and importance < 3.0):
            success = self.storage.store_short_term(entry)
        else:
            success = self.storage.store_long_term(entry)
        
        return memory_id if success else None
    
    def retrieve_memory(self, memory_id: str) -> Optional[MemoryEntry]:
        """Retrieve a specific memory by ID"""
        return self.storage.retrieve(memory_id)
    
    def search_memories(self, query: str, top_k: int = 10) -> List[MemoryEntry]:
        """Search memories by content"""
        return self.storage.search_by_content(query, top_k)
    
    def retrieve_by_association(self, seed_memory_id: str, depth: int = 2) -> List[MemoryEntry]:
        """Retrieve memories through associative pathways"""
        return self.retrieval.retrieve_by_association(seed_memory_id, depth)
    
    def retrieve_by_context(self, context: Dict[str, Any], top_k: int = 10) -> List[MemoryEntry]:
        """Retrieve memories by context similarity"""
        return self.retrieval.retrieve_by_context(context, top_k)
    
    def create_association(self, memory_id: str, related_memory_ids: List[str]):
        """Create association between memories"""
        self.retrieval.associate_memory(memory_id, related_memory_ids)
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get current memory system statistics"""
        with self.storage.lock:
            stats = self.storage.stats.copy()
            stats['total_memories'] = stats['short_term_count'] + stats['long_term_count']
            stats['hit_rate'] = stats['hits'] / max(stats['total_accesses'], 1)
            return stats
    
    def _consolidate_memory(self, data: Dict[str, Any]):
        """Background task to consolidate short-term to long-term memory"""
        # Implementation for consolidating important short-term memories to long-term
        pass
    
    def _cleanup_memory(self):
        """Background task to clean up old memories"""
        # Implementation for periodic cleanup
        pass
    
    def shutdown(self):
        """Shutdown the memory manager and all background workers"""
        self.running = False
        for _ in self.background_workers:
            self.task_queue.put(None)  # Shutdown signal
        for worker in self.background_workers:
            worker.join()


# Example usage
if __name__ == "__main__":
    # Initialize the memory system
    memory_manager = MultiThreadedMemoryManager()
    
    # Store some example memories
    memory_id1 = memory_manager.store_memory(
        "Had a great conversation with user about AI ethics",
        importance=4.0,
        context={"topic": "AI", "user": "user123", "time": "morning"},
        tags=["conversation", "AI", "ethics"]
    )
    
    memory_id2 = memory_manager.store_memory(
        "User prefers discussing technology topics",
        importance=5.0,
        context={"user": "user123", "preference": "tech"},
        tags=["preference", "technology"]
    )
    
    # Create association between related memories
    memory_manager.create_association(memory_id1, [memory_id2])
    
    # Retrieve memory
    retrieved = memory_manager.retrieve_memory(memory_id1)
    print(f"Retrieved: {retrieved.content if retrieved else 'Not found'}")
    
    # Retrieve by association
    associated = memory_manager.retrieve_by_association(memory_id1)
    print(f"Associated memories: {len(associated)}")
    
    # Search memories
    search_results = memory_manager.search_memories("AI")
    print(f"Search results: {len(search_results)}")
    
    # Get stats
    stats = memory_manager.get_memory_stats()
    print(f"Memory stats: {stats}")
    
    # Shutdown
    memory_manager.shutdown()
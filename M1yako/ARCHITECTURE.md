# M1yako Architecture Documentation

## Overview
M1yako is an advanced AI system designed with a modular architecture that separates functionality into three main components: Core AI, Suite (filters and tools), and Interfaces (live streaming, gaming, etc.). This architecture is inspired by Neuro-Sama, an AI VTuber system, with a focus on creating a robust, extensible AI system.

## Three Main Components

### 1. M1yako Core (本体)
The core AI system that handles neural processing and response generation:

- **Neural Network**: PyTorch-based transformer architecture with multi-head attention
- **Context Processing**: Handles conversation context and maintains coherent interactions
- **Response Generation**: Creates appropriate responses based on input and context
- **Integration Hub**: Coordinates between memory, filters, and interfaces

### 2. M1yako Suite (套件)
The filtering and tool suite that manages content and interaction quality:

- **Profanity Filter**: Filters inappropriate language with adjustable severity levels
- **Safety Filter**: Blocks harmful or dangerous content requests
- **Context Filter**: Manages conversation context length and relevance
- **Tone Control**: Adjusts response tone and style based on context

### 3. M1yako Interfaces (接口)
The interface system that connects to various platforms and applications:

- **Live Streaming**: Integration with platforms like Twitch, YouTube, Bilibili
- **Game Integration**: Connection to game engines (Unity, Unreal, custom)
- **Text Chat**: Support for Discord, Telegram, and other chat platforms
- **Extensible Architecture**: Easy addition of new interface types

## Key Systems

### Memory System
- **Multi-threaded Architecture**: Efficient concurrent memory operations
- **Dual Storage**: Short-term and long-term memory with different retention policies
- **Brain-like Retrieval**: Associative memory pathways mimicking human recall
- **Context-aware Search**: Semantic and contextual memory retrieval
- **Automatic Management**: Intelligent consolidation and cleanup of memories

### Neural Network Architecture
- **Transformer-based**: Modern attention mechanism for contextual understanding
- **Configurable**: Adjustable parameters for different performance requirements
- **Modular**: Easy to swap or upgrade different neural architectures

### Filtering System
- **Modular Design**: Easy to add new filter types
- **Configurable**: Adjustable sensitivity and behavior
- **Chain Processing**: Multiple filters can be applied in sequence
- **Statistics Tracking**: Monitor filter effectiveness and usage

## File Structure

```
/M1yako
├── config/                 # Configuration files
│   ├── etc.json           # System and neural network settings
│   ├── filter.json        # Filter configuration
│   ├── interface/         # Interface-specific configs
│   ├── main.json          # Main system configuration
│   ├── M1yako.toml        # Primary TOML config
│   ├── M1yako/           # M1yako-specific configs
│   └── suite/            # Suite-specific configs
├── memory/               # Memory storage
│   ├── deep_memory/      # Long-term memory storage
│   └── short_memory/     # Short-term memory storage
├── source/               # Source code
│   ├── main/             # Main application files
│   └── master/           # Master source tree
│       ├── core/         # Neural network implementation
│       ├── memory/       # Memory system implementation
│       ├── interface/    # Interface managers
│       └── suite/        # Filter suite implementation
├── mainconf.json         # Main configuration file
├── requirements.txt      # Python dependencies
├── README.md            # Project overview
└── ARCHITECTURE.md      # This document
```

## Technical Implementation

### Core AI Implementation
- **M1yakoCore**: Transformer-based neural network with multi-head attention
- **MultiHeadAttention**: Implements attention mechanisms for context understanding
- **TransformerBlock**: Combines attention and feed-forward networks
- **Context Management**: Maintains conversation history and context

### Memory System Implementation
- **MemoryEntry**: Data structure for individual memories with metadata
- **MemoryStorage**: Thread-safe storage with short and long-term memory
- **BrainLikeRetrieval**: Implements associative and contextual retrieval
- **MultiThreadedMemoryManager**: Main interface for memory operations

### Interface System Implementation
- **BaseInterface**: Abstract base class for all interfaces
- **TwitchInterface**: Live streaming platform integration
- **DiscordInterface**: Text chat platform integration
- **GameInterface**: Game engine integration
- **InterfaceManager**: Central interface management

### Filter Suite Implementation
- **BaseFilter**: Abstract base class for all filters
- **ProfanityFilter**: Content moderation for inappropriate language
- **SafetyFilter**: Protection against harmful content requests
- **ContextFilter**: Management of conversation context
- **FilterSuite**: Central filter management

## Design Philosophy

### Modularity
Each component is designed to be independent yet integrable, allowing for:
- Easy replacement of individual components
- Independent scaling of different subsystems
- Flexible configuration based on use case

### Scalability
- Multi-threaded memory operations
- Asynchronous interface handling
- Configurable neural network parameters
- Distributed-ready architecture

### Safety
- Multiple layers of content filtering
- Context-aware response generation
- Safety checks at multiple levels
- Configurable safety parameters

## Integration with Neuro-Sama Style Architecture

Like Neuro-Sama, M1yako is designed to be the AI brain that can be integrated with:
- Real-time rendering systems (Unity/C# for Live2D)
- Streaming software for live broadcasts
- Game engines for interactive experiences
- Multiple input/output modalities

The modular design allows M1yako to serve as the core AI while other systems handle presentation, streaming, and real-time interaction.

## Future Extensions

The architecture supports easy extension of:
- New interface types (VR platforms, mobile apps, etc.)
- Additional filter types (sentiment analysis, etc.)
- Alternative neural architectures (RNNs, CNNs, etc.)
- Memory storage backends (databases, cloud storage, etc.)
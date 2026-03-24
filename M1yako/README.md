# M1yako AI System

A chat-focused AI system with memory, filtering, and LLM inference capabilities, inspired by modular AI architecture.

## Architecture Overview

M1yako is designed with a modular architecture consisting of three main parts:

### 1. M1yako Core (Main AI)
- PyTorch-based neural network using transformer architecture
- Multi-head attention mechanism
- Embedding layers and feed-forward networks
- Context-aware response generation

### 2. M1yako Suite (Filters and Tools)
- Content filtering (profanity, safety, context)
- Response control and tone management
- Modular filter system for extensibility

### 3. M1yako Interface (Chat-only)
- Text chat interface (local/Discord/Telegram-style)
- Unified message routing and response dispatch
- Easy replacement with real chat SDK integrations

## Key Features

### Memory System
- **Multi-threaded**: Efficient concurrent memory operations
- **Dual Storage**: Short-term and long-term memory
- **Brain-like Retrieval**: Associative memory pathways
- **Context-aware**: Semantic and contextual search
- **Automatic Management**: Intelligent consolidation and cleanup

### Neural Network
- Transformer-based architecture
- PyTorch implementation
- Configurable model size and parameters
- Attention mechanisms for context understanding

### Filtering System
- Profanity filtering with adjustable levels
- Safety filtering for harmful content
- Context length management
- Tone control for appropriate responses

## File Structure

```
/M1yako
├── .git/
├── config/
│   ├── etc.json
│   ├── filter.json
│   ├── interface/
│   ├── main.json
│   ├── M1yako.toml
│   ├── M1yako/
│   └── suite/
├── memory/
│   ├── deep_memory/
│   └── short_memory/
├── source/
│   ├── main/
│   └── master/
│       ├── core/          # Neural network implementation
│       ├── memory/        # Memory system
│       ├── interface/     # Interface managers
│       └── suite/         # Filter suite
└── mainconf.json
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure the system by modifying files in the `config/` directory

3. Run the main system:
```bash
python test_m1yako.py
```

## Configuration

The system is configured through JSON and TOML files in the `config/` directory:
- `main.json`: Main system configuration
- `etc.json`: System and neural network settings
- `filter.json`: Content and response filtering settings
- `M1yako.toml`: Primary configuration in TOML format

## Inspiration

This project draws inspiration from Neuro-Sama, an AI VTuber system that uses Python as the core with C# integration for Unity and Live2D rendering. M1yako focuses on the AI and interaction logic while maintaining a modular architecture that could be extended with similar rendering and streaming capabilities.

## License

MIT License - see the LICENSE file for details.
# OpenAI Harmony Response Format - Reverse Engineering Analysis

## Executive Summary

OpenAI Harmony is a specialized response format library designed for OpenAI's open-weight model series (gpt-oss). **This library is the formatting/parsing layer only - it does NOT include the AI model itself.**

The library provides consistent formatting for rendering and parsing conversational AI interactions with support for multiple channels, tool calling, reasoning outputs, and structured conversations. It sits between your application and OpenAI's models that understand the Harmony token format.

## ⚠️ Model Dependency

This library requires integration with:
- OpenAI's API or compatible model service
- A model trained to understand Harmony formatting tokens (`<|start|>`, `<|message|>`, `<|end|>`, etc.)
- Your integration code to send formatted tokens to the model and receive responses

## Architecture Overview

### Core Components

1. **Chat Module (`chat.rs`)** - Defines conversation structure and data types
2. **Encoding Module (`encoding.rs`)** - Handles rendering and parsing of conversations to/from tokens
3. **Registry Module (`registry.rs`)** - Manages different encoding configurations
4. **Tiktoken Module (`tiktoken.rs`)** - Implements BPE tokenization (based on tiktoken)
5. **Tiktoken Extensions (`tiktoken_ext/`)** - Provides pre-configured encodings

### Key Data Structures

#### Message Structure
```rust
pub struct Message {
    pub author: Author,           // Role and optional name
    pub recipient: Option<String>, // Target recipient (for tool calls)
    pub content: Vec<Content>,    // Message content (text, system, or developer)
    pub channel: Option<String>,  // Channel for message routing
    pub content_type: Option<String>, // Optional content type specification
}
```

#### Role Types
- **User**: End user messages
- **Assistant**: AI model responses
- **System**: System-level configuration and identity
- **Developer**: Developer instructions and tools
- **Tool**: Tool response messages

#### Content Types
1. **TextContent**: Plain text messages
2. **SystemContent**: System configuration (model identity, reasoning effort, tools, channels)
3. **DeveloperContent**: Developer instructions and tool definitions

### Message Format Structure

The harmony format uses special tokens to structure conversations:

```
<|start|>{role}<|message|>{content}<|end|>
<|start|>{role}<|channel|>{channel_name}<|message|>{content}<|end|>
<|start|>{role} to={recipient}<|message|>{content}<|call|>  # Tool calls
```

#### Special Tokens
- `<|start|>` (200006): Message start marker
- `<|message|>` (200008): Content start marker
- `<|end|>` (200007): Message end marker
- `<|channel|>` (200005): Channel marker
- `<|call|>` (200012): Tool call end marker
- `<|return|>` (200002): Training completion marker
- `<|constrain|>` (200003): Constrained format marker

### Reasoning and Channel System

#### Reasoning Effort Levels
- **Low**: Minimal chain-of-thought
- **Medium**: Moderate reasoning (default)
- **High**: Extensive reasoning process

#### Channel System
The library supports multiple communication channels:
- **analysis**: Internal reasoning and analysis
- **commentary**: Model commentary and explanations
- **final**: Final user-facing responses

Channels enable the model to separate internal reasoning from final outputs, with automatic dropping of analysis when final responses are complete.

### Tool Integration

#### Tool Namespaces
The system supports organized tool definitions through namespaces:

1. **Functions namespace**: General function calling
2. **Browser namespace**: Web browsing capabilities
3. **Python namespace**: Code execution environment

#### Tool Definition Structure
```rust
pub struct ToolDescription {
    pub name: String,
    pub description: String,
    pub parameters: Option<serde_json::Value>, // JSON Schema
}
```

### Tokenization System

#### CoreBPE Implementation
- Based on tiktoken's byte-pair encoding
- Thread-local regex optimization for performance
- Support for special tokens and unstable token completion
- Memory-efficient caching through token reuse

#### Encoding Configuration
- **o200k_harmony**: Primary harmony encoding (1M context, 524K action length)
- Context window: 1,048,576 tokens (2^20)
- Max action length: 524,288 tokens (2^19)
- Uses o200k_base vocabulary with harmony-specific special tokens

### Streaming Parser

#### StreamableParser Features
- Incremental token consumption
- Real-time message parsing
- State management (ExpectStart → Header → Content)
- Content delta tracking for streaming responses
- Stop token detection

#### Parser States
1. **ExpectStart**: Waiting for `<|start|>` token
2. **Header**: Processing message header (role, channel, recipient)
3. **Content**: Processing message content until stop token

### Key Algorithms

#### Message Rendering Process
1. Render `<|start|>` token
2. Render role and optional name
3. Render recipient if specified (`to={recipient}`)
4. Render channel if specified (`<|channel|>{channel}`)
5. Render content type if specified
6. Render `<|message|>` token
7. Render content blocks
8. Render appropriate end token (`<|end|>`, `<|call|>`, or `<|return|>`)

#### Conversation Rendering Options
- **Training mode**: Replaces `<|end|>` with `<|return|>` for final assistant messages
- **Completion mode**: Adds next turn role for inference
- **Auto-drop analysis**: Removes analysis channel messages when final response exists

### Performance Optimizations

1. **Thread-local regex cloning**: Avoids contention on regex scratch space
2. **Token vocabulary as cache**: Eliminates need for separate BPE merge caching
3. **FxHashMap usage**: ~5-10% performance improvement over standard HashMap
4. **Sorted token bytes**: Efficient prefix matching for unstable token completion

### JSON Schema to TypeScript Conversion

The library includes sophisticated JSON schema to TypeScript type conversion for tool parameter definitions, handling:
- Object types with properties and required fields
- Union types (oneOf)
- Enum types
- Array types
- Nullable types
- Default values and descriptions

## Security Considerations

1. **Input validation**: All message components are validated during parsing
2. **Role restrictions**: SystemContent only in system messages, DeveloperContent only in developer messages
3. **Hash verification**: Vocabulary files are hash-verified during loading
4. **Memory safety**: Rust's ownership system prevents memory vulnerabilities

## Dependencies Analysis

### Core Dependencies
- `serde`: Serialization framework
- `anyhow`: Error handling
- `fancy-regex`: Advanced regex support
- `rustc-hash`: High-performance hashing
- `base64`: Base64 encoding/decoding
- `reqwest`: HTTP client for vocabulary download
- `sha1/sha2`: Cryptographic hashing

### Optional Features
- `python-binding`: PyO3 bindings for Python integration
- `wasm-binding`: WebAssembly support with wasm-bindgen

## Usage Patterns

### Basic Conversation Creation
```rust
let convo = Conversation::from_messages([
    Message::from_role_and_content(Role::System, SystemContent::new()),
    Message::from_role_and_content(Role::User, "Hello!"),
]);
let tokens = encoding.render_conversation_for_completion(&convo, Role::Assistant, None)?;
```

### Tool Integration
```rust
let system_content = SystemContent::new()
    .with_browser_tool()
    .with_required_channels(["analysis", "commentary", "final"]);
```

### Streaming Parsing
```rust
let mut parser = StreamableParser::new(encoding.clone(), Some(Role::Assistant))?;
for token in tokens {
    parser.process(token)?;
}
let messages = parser.into_messages();
```

## Testing Strategy

The library includes comprehensive tests covering:
- Basic conversation rendering and parsing
- Different reasoning effort levels
- Tool integration scenarios
- Channel behavior and analysis dropping
- Streaming parser functionality
- Error handling and edge cases

Test data files provide canonical examples of expected token sequences for validation.
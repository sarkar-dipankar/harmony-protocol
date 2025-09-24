# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Essential Commands

### Core Development
```bash
# Build the library
cargo build

# Run all tests (unit + integration)
cargo test

# Run a specific test
cargo test test_name

# Run integration tests only
cargo test --test integration_test

# Run benchmarks
cargo bench

# Run examples
cargo run --example basic_usage
cargo run --example tool_integration
cargo run --example streaming_parser
cargo run --example channel_management

# Lint and format
cargo clippy
cargo fmt
```

### Multi-Platform Features
```bash
# Build with Python bindings
cargo build --features python-binding

# Build with WebAssembly support
cargo build --features wasm-binding

# Test Python bindings
cd python && python setup.py develop && python examples/basic_usage.py

# Build WASM demo
cd www && npm install && npm run build
```

### Documentation
```bash
# Generate and test documentation
cargo doc --open
cargo test --doc
```

## Architecture Overview

### Core Library Structure
This is a **formatting/parsing library only** - it does NOT include an AI model. Users must integrate with OpenAI's API to complete the pipeline: Format → OpenAI Model → Parse.

**Primary Modules:**
- **`chat.rs`**: Core conversation structures (Message, Role, Content, SystemContent) with builder patterns
- **`encoding.rs`**: The heart of the library - rendering conversations to tokens and parsing responses with StreamableParser (1440+ lines)
- **`registry.rs`**: Encoding configuration management and loading
- **`tiktoken.rs`**: BPE tokenization with thread-safe processing (525 lines)
- **`tiktoken_ext/`**: Vocabulary management and caching

### Key Concepts

**Message Flow:**
1. Build conversations with `Message::from_role_and_content()`
2. Render to tokens with `encoding.render_conversation_for_completion()`
3. Send tokens to OpenAI model (user integration required)
4. Parse response with `encoding.parse_messages_from_completion_tokens()`

**Special Token System:**
- Uses harmony formatting tokens: `<|start|>`, `<|message|>`, `<|end|>`, `<|channel|>`, `<|call|>`
- Token values mapped in encoding.rs (e.g., `<|start|>` = 200006)

**Multi-Channel Communication:**
- Supports analysis, commentary, and final channels
- Auto-dropping of analysis when final response exists
- Channel routing through `message.with_channel()`

**Tool Integration:**
- Organized through `ToolNamespaceConfig` with JSON schemas
- Built-in browser and Python tool support
- Custom function tools with parameter validation

**Streaming Parser:**
- Real-time token processing with state machine (ExpectStart → Header → Content)
- UTF-8 boundary handling for incomplete sequences
- Content delta tracking for live streaming UX

### Content Type System

**SystemContent**: Model identity, reasoning effort, tool definitions, channel configs
**DeveloperContent**: Instructions and tool namespace management
**TextContent**: Plain text messages

**Role Restrictions**: SystemContent only in system messages, DeveloperContent only in developer messages

### Performance Characteristics
- Context window: 1,048,576 tokens (1M)
- Max action length: 524,288 tokens (512K)
- Thread-local regex optimization for concurrent processing
- Memory-efficient streaming with minimal buffering

## Testing Strategy

**Unit Tests** (`src/tests.rs`): Core functionality, role conversions, builder patterns
**Integration Tests** (`tests/integration_test.rs`): Full roundtrips, streaming parser, tool validation
**Documentation Tests**: All README examples compile and run
**Benchmarks** (`benches/benchmarks.rs`): 7 performance suites covering major operations

Tests handle network unavailability gracefully - encoding loading may fail in isolated environments but library functionality is maintained.

## Cross-Platform Bindings

**Python**: PyO3 bindings in `src/py_module.rs` with matching API in `python/`
**WebAssembly**: wasm-bindgen support in `src/wasm_module.rs` with demo in `www/`

Both bindings maintain full API compatibility with Rust core.

## Important Implementation Notes

- All examples and documentation emphasize this library requires OpenAI model integration
- Vocabulary files are downloaded and cached from OpenAI servers on first use
- Thread-safe tokenization using thread-local regex instances
- Error handling designed for production use with comprehensive Result types
- Builder patterns throughout for ergonomic API construction
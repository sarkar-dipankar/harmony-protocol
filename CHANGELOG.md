# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

Version 0.1.0 is on crates.io (published 2025-09-24) but has no git tag. The next tagged release should use a new version number.

### Added

- Rust implementation of OpenAI's Harmony response format: conversations, messages, roles and channels (analysis, commentary, final).
- Rendering and parsing of Harmony token sequences with tiktoken encodings and the Harmony special tokens.
- Streaming parser for incremental token-by-token output.
- Tool definitions organised by namespace.
- Optional Python bindings (`python-binding` feature, PyO3) and WebAssembly bindings (`wasm-binding` feature).
- Examples, integration tests and Criterion benchmarks.
- Apache-2.0 LICENSE file, matching the licence already declared in `Cargo.toml` and the README.

[Unreleased]: https://github.com/sarkar-dipankar/harmony-protocol/commits/main

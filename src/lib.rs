#![doc = include_str!("../README.md")]

pub mod chat;
pub mod encoding;
mod registry;
mod tiktoken;
pub mod tiktoken_ext;

pub use encoding::{HarmonyEncoding, StreamableParser, RenderConversationConfig, RenderOptions};
pub use registry::{load_harmony_encoding, HarmonyEncodingName};

#[cfg(test)]
pub mod tests;

#[cfg(feature = "python-binding")]
mod py_module;

#[cfg(feature = "wasm-binding")]
mod wasm_module;
# Offline AI Research Hub (iOS & Cross-Platform Prototype)

An offline-first AI research assistant built for the poidh Offline AI Research App Bounty. Designed to answer complex research questions (explanation, comparison, synthesis, and reasoning) completely offline with verifiable inline citations and zero network requests.

Live Web Showcase: https://research-hub-theta-seven.vercel.app

## Architecture

1. On-Device Hybrid Retrieval (SQLite FTS5 + BM25)
   - Pre-indexed local knowledge packs (data/knowledge.db) built with scripts/build_corpus.py.
   - Sub-second lexical retrieval (BM25) over Wikipedia, arXiv, OpenStax, and First Aid articles.
2. Local LLM Synthesis (llama.cpp + Metal GPU on iOS)
   - Runs quantized GGUF models (Qwen3-4B-Instruct-Q4_K_M or Qwen2.5-1.5B-Instruct-Q4_K_M) behind the LLMEngine protocol.
   - Grounded prompting with [1], [2] inline citations and honest abstention when no local source matches.
3. Zero-Network Enforcement
   - OfflineURLProtocol blocks all URLSession requests in the research pipeline.
   - GitHub Actions macOS CI verifies OfflineResearchCore compilation and unit tests on every push.

## Resource Budget Compliance

- RAM Usage: ~1.4 GB (Qwen2.5-1.5B) to ~4.8 GB (Qwen3-4B) / ~9.8 GB (35B-A3B MoE 2-bit) — within the 12 GB RAM ceiling.
- Storage Budget: ~14.2 GB with full knowledge packs + model weights — under the 50 GB limit.
- Network Usage: 0 bytes during research, retrieval, and inference.

## Reproduction Steps

A. Build the Local Knowledge Pack (SQLite FTS5):
    python3 scripts/build_corpus.py

B. Build & Run the iOS App (macOS + Xcode):
    cd ios
    swift test
    brew install xcodegen
    xcodegen generate
    open OfflineResearch.xcodeproj

C. Run the Web Prototype Locally (Termux / Node.js):
    npm install
    npx next dev --webpack

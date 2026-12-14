# Offline AI Research Hub (iOS & Cross-Platform)

An offline-first AI research assistant built for the poidh Offline AI Research App Bounty. Designed to answer research questions (explanation, comparison, synthesis, and reasoning) completely offline with verifiable inline citations and zero network requests.

- Live Web Showcase & Interactive Prototype: https://research-hub-theta-seven.vercel.app
- GitHub Repository: https://github.com/andryaoe/research-hub

## Features & Architecture

1. On-Device Retrieval Engine (SQLite FTS5 + BM25)
   - Pre-indexed offline knowledge pack (data/knowledge.db) generated via scripts/build_corpus.py across 800+ Wikipedia articles (AI, Distributed Systems, Cryptography, Quantum Physics, Molecular Biology, First Aid, Macroeconomics, and History).
   - Fast lexical BM25 ranking with source attribution and honest abstention when no local source matches.
2. Local LLM Synthesis Interface (llama.cpp / Metal GPU on iOS)
   - SwiftUI iOS app (ios/App/OfflineResearchApp.swift) backed by OfflineResearchCore (SQLiteFTSRetriever + LLMEngine protocol) for quantized on-device GGUF models (e.g. Qwen2.5-1.5B, Qwen3-4B, or disk-streamed MoE).
3. Zero-Network Enforcement & CI Verification
   - OfflineURLProtocol blocks all URLSession network calls at runtime on iOS.
   - GitHub Actions macOS CI (.github/workflows/ios-build.yml) compiles and tests OfflineResearchCore on every push.

## Resource Budget

- RAM Ceiling: ~1.4 GB to ~4.8 GB (strictly within 12 GB RAM limit)
- Storage Budget: Well within the 50 GB limit
- Network Usage: 0 bytes during offline search and inference

## Reproduction Steps

1. Build the SQLite FTS5 knowledge database & web corpus:
    python3 scripts/build_corpus.py

2. Run Swift Core tests & generate Xcode project (macOS):
    cd ios
    swift test
    brew install xcodegen
    xcodegen generate
    open OfflineResearch.xcodeproj

3. Run the Web UI locally:
    npm install
    npx next dev --webpack

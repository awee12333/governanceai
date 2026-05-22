# GovernanceAI

## Domain
DAO Governance

## Description
DAO governance proposal analysis and voting recommendation engine

## Multi-Agent Architecture
- Agent 1: Proposal Parser
- Agent 2: Impact Analyzer
- Agent 3: Sentiment Scanner
- Agent 4: Recommendation Engine

## Target Token Consumption
~2M/day

## MiMo API Integration
- Model: mimo-v2.5 (or mimo-100t)
- Endpoint: OpenAI-compatible (https://platform.xiaomimimo.com/v1/chat/completions)
- Pattern: Multi-agent pipeline with token tracking

## Key Patterns (from successful repos)
1. Deterministic + LLM hybrid (verified facts → LLM reasoning)
2. Pydantic models for type safety
3. SQLite token tracking
4. CLI + Web dashboard
5. Async pipeline with retry logic
6. Comprehensive test suite
7. Proof bundle (screenshots, reports)

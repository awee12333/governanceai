# 🏛️ GovernanceAI

**Read every proposal. Vote like you read every proposal.**

AI-powered DAO governance analysis platform with proposal summarization, impact assessment, and voting recommendations. Powered by MiMo API.

## Architecture

```
Proposals → [1. ProposalCollector] → [2. ProposalSummarizer] → [3. ImpactAssessor]    ─┐
              (Deterministic)          (LLM: mimo-v2.5)         [4. VoteRecommender]   ─┘ (parallel)
                                                                 (LLM: mimo-v2.5)
                                                                [5. DelegateAnalyzer]
                                                                 (LLM: mimo-v2.5)
```

| Agent | Type | Model | Purpose |
|-------|------|-------|---------|
| Proposal Collector | Deterministic | — | Gather proposals from DAOs |
| Proposal Summarizer | LLM | mimo-v2.5 | Plain-English summaries |
| Impact Assessor | LLM | mimo-v2.5pro | Deep impact and risk analysis |
| Vote Recommender | LLM | mimo-v2.5 | For/against/abstain recommendations |
| Delegate Analyzer | LLM | mimo-v2.5 | Delegate voting pattern analysis |

**Token target:** ~9M tokens/day

## Quick Start

```bash
uv venv .venv && source .venv/bin/activate && uv pip install -e ".[dev]"
export MIMO_API_KEY="your-key"
governanceai analyze AAVE-123
governanceai proposals
uvicorn governanceai.api.app:app --port 8000
```

### Frontend
```bash
cd frontend && npm install && npm run dev
```

## License
Apache 2.0

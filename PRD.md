# GovernanceAI — Product Requirements Document

**Version:** 1.0
**Date:** 2026-05-22
**Status:** Draft for MiMo 100T Grant Application
**Target Token Consumption:** 2,000,000 tokens/day

---

## 1. Executive Summary

| Field | Value |
|---|---|
| **Project Name** | GovernanceAI |
| **Tagline** | *Read every proposal. Vote like you read every proposal.* |
| **One-line Description** | An AI-powered DAO governance analyst that ingests on-chain and forum proposals, evaluates impact, scans community sentiment, and produces auditable voting recommendations. |
| **Target Daily Tokens** | 2,000,000 (≈60M/month) |
| **Primary Model** | `mimo-v2.5` (with selective `mimo-100t` escalation for high-stakes proposals) |
| **Key Differentiator** | A four-agent **deterministic + LLM hybrid pipeline** that grounds reasoning in verified on-chain facts, rather than free-form summarization. Every recommendation ships with a Pydantic-typed evidence bundle. |

GovernanceAI turns the 30–90 minute task of properly evaluating a DAO proposal into a 30-second decision, without asking voters to trust a black box. The system is intentionally split into specialist agents so each step is independently testable, auditable, and replayable.

---

## 2. Problem Statement

### 2.1 The Problem

DAO governance has scaled faster than human attention. A delegate covering 10 protocols sees 50–200 proposals per month, each with:

- Multi-thousand-word forum context spread across Discourse, Snapshot, and Tally
- On-chain calldata that few voters can read
- Sentiment scattered across Discord, X/Twitter, and forum reactions
- Tokenomics and treasury implications that require modeling, not skimming

The result is well-documented: **voter participation in major DAOs hovers between 3% and 15%**, and a small set of professional delegates effectively decide outcomes — not because they are more thoughtful, but because they have the time.

### 2.2 Target Users

1. **Active delegates** managing voting power across multiple DAOs (Uniswap, Arbitrum, Optimism, Aave, Compound, MakerDAO, ENS).
2. **Protocol governance teams** drafting proposals and wanting pre-flight feedback.
3. **Token holders** with material positions who currently abstain due to research cost.
4. **Governance researchers and journalists** producing weekly digests.

### 2.3 Current Limitations

| Existing approach | Limitation |
|---|---|
| Manual reading | 30–90 minutes/proposal, doesn't scale across DAOs |
| Delegate Twitter threads | Opinionated, not reproducible, single point of view |
| Snapshot/Tally summaries | Surface-level metadata; no impact modeling |
| Generic LLM ("summarize this proposal") | Hallucinates calldata semantics, misses on-chain context, no audit trail |
| Existing governance dashboards | Read-only data; no synthesis |

GovernanceAI's wedge: **typed, traceable analysis** — every claim in the recommendation can be linked back to either a deterministic fact (on-chain state, vote counts) or a specific LLM call with logged tokens.

---

## 3. Architecture Design

### 3.1 Pipeline Diagram

```
                   ┌─────────────────────────────────────────────┐
                   │             Proposal Source (URL/ID)         │
                   │  Snapshot · Tally · Discourse · Forum scrape │
                   └────────────────────┬────────────────────────┘
                                        │ raw_text, calldata, metadata
                                        ▼
        ┌───────────────────────────────────────────────────┐
        │  Agent 1: Proposal Parser  (LLM, mimo-v2.5)        │
        │  - Title, summary, action items, calldata decode   │
        │  - Output: ParsedProposal (Pydantic)               │
        └────────────────────┬──────────────────────────────┘
                             │ ParsedProposal
                ┌────────────┼─────────────────┐
                ▼            ▼                 ▼
   ┌───────────────────┐  ┌──────────────────┐  ┌───────────────────┐
   │ Agent 2:          │  │ Agent 3:         │  │  (parallel fan-out)│
   │ Impact Analyzer   │  │ Sentiment        │  │                    │
   │ (LLM, mimo-v2.5)  │  │ Scanner          │  │                    │
   │ - treasury delta  │  │ (deterministic)  │  │                    │
   │ - risk surface    │  │ - vote counts    │  │                    │
   │ - precedents      │  │ - reactions      │  │                    │
   │                   │  │ - delegate stance│  │                    │
   └─────────┬─────────┘  └────────┬─────────┘  │                    │
             │ ImpactReport        │ SentimentReport                  │
             └─────────┬───────────┘                                  │
                       ▼                                              │
        ┌───────────────────────────────────────────────────┐         │
        │  Agent 4: Recommendation Engine                    │         │
        │  (LLM, mimo-v2.5 or mimo-100t for high-stakes)     │         │
        │  - synthesizes parsed + impact + sentiment         │         │
        │  - outputs vote (FOR/AGAINST/ABSTAIN) + rationale  │         │
        │  - confidence score 0.0–1.0                        │         │
        └────────────────────┬──────────────────────────────┘         │
                             │ Recommendation                          │
                             ▼                                         │
                   ┌─────────────────────┐                             │
                   │ SQLite token_log    │◄────────────────────────────┘
                   │ + run_artifacts/    │
                   └──────────┬──────────┘
                              ▼
           ┌──────────────────────────────────┐
           │ CLI (Click+Rich) · Web (FastAPI) │
           └──────────────────────────────────┘
```

### 3.2 Agent Roles

| # | Agent | Type | Why this split |
|---|---|---|---|
| 1 | Proposal Parser | LLM | Unstructured prose → structured fields. One job, easy to eval. |
| 2 | Impact Analyzer | LLM | Reasoning-heavy; benefits from larger context, separate from parsing. |
| 3 | Sentiment Scanner | Deterministic | Vote tallies and reaction counts are facts, not opinions. Zero LLM tokens. |
| 4 | Recommendation Engine | LLM | Synthesis only — fed structured outputs from 1–3, not raw text. |

### 3.3 Data Flow

1. **Ingest** — User passes a Snapshot URL, Tally proposal ID, or raw text. Source adapters (deterministic) normalize to a `RawProposal`.
2. **Parse** — Agent 1 emits `ParsedProposal` (typed, validated).
3. **Fan-out** — Agents 2 and 3 run **in parallel** (`asyncio.gather`) on `ParsedProposal`.
4. **Synthesize** — Agent 4 receives `ParsedProposal + ImpactReport + SentimentReport` and emits `Recommendation`.
5. **Persist** — Every LLM call logs `(run_id, agent, model, prompt_tokens, completion_tokens, cost_estimate, latency_ms, ts)` to SQLite. Artifacts (raw text, intermediate JSON) saved to `run_artifacts/<run_id>/`.

### 3.4 Error Handling

| Failure mode | Handling |
|---|---|
| MiMo API 429 / 5xx | `tenacity` exponential backoff: 3 retries, jitter, max 30s |
| LLM returns invalid JSON | Pydantic validation → one repair retry with error fed back → fail run with `ParseError` |
| Source adapter timeout | 30s per adapter; partial proposals marked `degraded=true` |
| Agent timeout (>90s) | Cancel via `asyncio.wait_for`; downstream agents receive `None` and surface `ABSTAIN` with reason |
| Cascading failure | If Parser fails, abort. If Impact OR Sentiment fails, Recommendation runs with reduced confidence (capped at 0.5). |
| Graceful shutdown | SIGINT/SIGTERM → finish in-flight agent, persist partial state, exit cleanly. |

---

## 4. Agent Specifications

### 4.1 Agent 1 — Proposal Parser

- **Purpose:** Convert raw proposal text + calldata into a typed `ParsedProposal`.
- **Model:** `mimo-v2.5`
- **Token estimate per call:** ~3,500 prompt + 800 completion = **4,300 tokens**

**Input model:**
```python
class RawProposal(BaseModel):
    source: Literal["snapshot", "tally", "discourse", "raw"]
    proposal_id: str
    title: str | None
    body: str  # full markdown / forum text
    calldata: list[CalldataAction] | None
    author: str | None
    created_at: datetime
    dao: str  # e.g. "uniswap", "arbitrum"
```

**Output model:**
```python
class ParsedProposal(BaseModel):
    proposal_id: str
    dao: str
    title: str
    one_line_summary: str = Field(max_length=200)
    proposal_type: Literal[
        "treasury", "parameter_change", "upgrade",
        "grant", "delegate", "constitutional", "other"
    ]
    action_items: list[ActionItem]
    requested_amount_usd: float | None
    target_contracts: list[str]
    decoded_calldata: list[DecodedCall]
    raw_excerpt: str = Field(max_length=2000)
```

**System prompt outline:**
> You are a DAO governance proposal parser. Given the raw text and calldata of a proposal, extract a structured summary. Be conservative: if a field cannot be determined from the text, return `null`. Do not infer dollar amounts that are not explicitly stated. Respond with valid JSON matching the provided schema. Never include commentary.

### 4.2 Agent 2 — Impact Analyzer

- **Purpose:** Estimate the proposal's effect on treasury, protocol risk, token holders, and ecosystem.
- **Model:** `mimo-v2.5` (escalates to `mimo-100t` if `proposal_type ∈ {upgrade, constitutional}` OR `requested_amount_usd > 5_000_000`).
- **Token estimate per call:** ~5,000 prompt + 1,500 completion = **6,500 tokens**

**Input:** `ParsedProposal`

**Output model:**
```python
class ImpactReport(BaseModel):
    treasury_delta_usd: float | None
    treasury_delta_pct: float | None
    risk_dimensions: dict[Literal[
        "smart_contract", "economic", "centralization",
        "regulatory", "reputational"
    ], RiskScore]  # each scored 0–10 with rationale
    affected_stakeholders: list[Stakeholder]
    precedent_proposals: list[str]  # IDs of similar past proposals
    reversibility: Literal["reversible", "hard", "irreversible"]
    time_sensitivity: Literal["low", "medium", "high"]
    summary: str = Field(max_length=600)
```

**System prompt outline:**
> You are a DAO impact analyst. Given a structured proposal, estimate its impact along treasury, risk, stakeholder, and precedent dimensions. Score each risk 0–10 with one-sentence justification. Cite specific clauses from the proposal. If you do not have enough information, score conservatively and say so. Output strict JSON.

### 4.3 Agent 3 — Sentiment Scanner (Deterministic)

- **Purpose:** Quantify community signal *without* LLM tokens.
- **Type:** Deterministic — pure Python, no LLM calls.
- **Token estimate per call:** **0 tokens** (this is the point of the hybrid design).

**Input:** `ParsedProposal` + adapter handles to Snapshot/Tally/Discourse APIs.

**Output model:**
```python
class SentimentReport(BaseModel):
    onchain_votes: VoteTally  # for / against / abstain, by voting power
    forum_engagement: ForumStats  # post count, unique authors, reply depth
    reaction_breakdown: dict[str, int]  # "+1", "heart", "rocket", etc.
    top_delegate_stances: list[DelegateStance]
    polarization_index: float  # 0.0 (consensus) → 1.0 (split)
    quorum_progress_pct: float
    bot_score: float = Field(ge=0.0, le=1.0)  # heuristic, not LLM
```

**Implementation:**
- Pulls vote counts via Snapshot/Tally GraphQL.
- Forum stats via Discourse REST API (`/t/{slug}.json`).
- Polarization = 1 − |for_pct − against_pct| weighted by participation.
- Bot score = heuristic on account age, vote pattern uniformity, voting power concentration.

**Why deterministic:** vote counts and reaction tallies are *facts*. Sending them through an LLM would burn tokens and introduce hallucination risk. This agent contributes ground truth that anchors Agent 4.

### 4.4 Agent 4 — Recommendation Engine

- **Purpose:** Synthesize a `Recommendation` from upstream outputs.
- **Model:** `mimo-v2.5` default; `mimo-100t` for proposals where `ImpactReport.reversibility == "irreversible"` OR any risk dimension ≥ 8.
- **Token estimate per call:** ~6,000 prompt + 2,000 completion = **8,000 tokens**

**Input:** `ParsedProposal + ImpactReport + SentimentReport`

**Output model:**
```python
class Recommendation(BaseModel):
    proposal_id: str
    vote: Literal["FOR", "AGAINST", "ABSTAIN"]
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str = Field(max_length=1500)
    key_risks: list[str]
    key_benefits: list[str]
    conditions: list[str]  # "would change to FOR if X were modified"
    dissenting_view: str = Field(max_length=400)  # steelman the other side
    sources_cited: list[CitationRef]  # back to parsed/impact/sentiment fields
    model_used: str
    generated_at: datetime
```

**System prompt outline:**
> You are a DAO governance analyst writing a voting recommendation. You will be given a parsed proposal, an impact report, and a sentiment report. Use ONLY the information provided. Output a vote (FOR / AGAINST / ABSTAIN), confidence 0–1, rationale grounded in specific cited fields, and a steelmanned dissenting view. If sentiment is sharply split (polarization > 0.7), default to ABSTAIN unless impact is clearly net-positive. Output strict JSON.

---

## 5. Token Consumption Plan

### 5.1 Per-run Breakdown

| Agent | Model | Prompt | Completion | Total |
|---|---|---:|---:|---:|
| 1. Parser | mimo-v2.5 | 3,500 | 800 | 4,300 |
| 2. Impact Analyzer | mimo-v2.5 | 5,000 | 1,500 | 6,500 |
| 3. Sentiment Scanner | — | 0 | 0 | 0 |
| 4. Recommendation | mimo-v2.5 | 6,000 | 2,000 | 8,000 |
| **Per proposal (typical)** | | **14,500** | **4,300** | **18,800** |
| High-stakes uplift (≈10%) | mimo-100t | +3,000 | +1,500 | +4,500 |
| **Blended average** | | | | **~19,300** |

### 5.2 Volume Targets

To hit **2,000,000 tokens/day** at ~19,300 tokens/proposal:
- **~104 full proposal analyses/day**
- Plus ~50 *partial reruns* (re-parse after forum updates) at ~5,000 tokens each = 250,000 tokens
- Plus ~30 *delegate Q&A* sessions ("explain why you recommended X") at ~6,000 tokens each = 180,000 tokens
- **Daily total: ~2,000,000 tokens**

### 5.3 Projections

| Window | Proposals | Tokens |
|---|---:|---:|
| Daily | ~104 | 2,000,000 |
| Weekly | ~730 | 14,000,000 |
| Monthly | ~3,150 | 60,000,000 |
| Quarterly | ~9,400 | 180,000,000 |

### 5.4 Scaling Strategy

1. **Phase 1 (MVP):** 5 DAOs, ~30 proposals/day → ~600K tokens/day.
2. **Phase 2 (Beta):** 15 DAOs, on-demand re-analysis, delegate Q&A → ~1.2M/day.
3. **Phase 3 (GA):** 30+ DAOs, daily digest emails, webhook subscriptions → ~2M/day target.
4. **Phase 4 (Scale):** Custom delegate personas (each delegate's voting history fine-tunes recommendation prompt), per-DAO knowledge bases → 5M+/day.

**Cost guards:**
- Daily token budget enforced at SQLite layer: agent refuses new runs if `today_total + projected > daily_cap`.
- Per-agent cap (e.g., Recommendation can never exceed 50% of daily budget alone).
- High-stakes escalation to `mimo-100t` requires explicit config flag, logged per run.

---

## 6. Technical Stack

| Layer | Choice | Reason |
|---|---|---|
| Language | Python 3.10+ | `match` statements, modern typing, broad ML ecosystem |
| LLM API | MiMo (OpenAI-compatible) via `openai` SDK | Drop-in client, easy local mock |
| HTTP | `httpx` (async) + `tenacity` retries | Async parallel fan-out for agents 2 & 3 |
| Validation | Pydantic v2 | Typed agent contracts, JSON schema export for prompts |
| Storage | SQLite (WAL mode) | Zero-ops, sufficient for token logs and run history |
| CLI | `click` + `rich` | Color-coded recommendation output, progress bars |
| Web | FastAPI + minimal SPA (HTMX or Preact) | Async-native, OpenAPI for free |
| Source adapters | Snapshot GraphQL, Tally GraphQL, Discourse REST | Official APIs, no scraping |
| Testing | `pytest` + `pytest-asyncio` + `respx` (mock httpx) | No network in tests; recorded fixtures |
| Lint/format | `ruff` + `mypy --strict` on agent modules | Catches Pydantic mismatches early |
| Packaging | `uv` + `pyproject.toml` | Fast installs, lockfile |

**MiMo client wrapper (sketch):**
```python
client = openai.OpenAI(
    base_url="https://platform.xiaomimimo.com/v1",
    api_key=os.environ["MIMO_API_KEY"],
)

async def call_agent(agent: str, model: str, messages: list[dict],
                    schema: type[BaseModel]) -> BaseModel:
    resp = await with_retries(lambda: client.chat.completions.create(
        model=model, messages=messages,
        response_format={"type": "json_object"},
    ))
    log_tokens(agent=agent, model=model, usage=resp.usage, run_id=...)
    return schema.model_validate_json(resp.choices[0].message.content)
```

---

## 7. Implementation Roadmap

### Phase 1 — MVP (Weeks 1–3)
- Single-DAO ingestion (Uniswap via Snapshot)
- Agents 1, 2, 4 working end-to-end
- Sentiment Scanner reads Snapshot vote counts only
- CLI: `governanceai analyze <proposal_url>`
- SQLite token log; pytest suite with mocked transport
- **Exit criteria:** 10 historical Uniswap proposals analyzed, recommendations match expert consensus on ≥7/10

### Phase 2 — Beta (Weeks 4–6)
- 5 DAOs supported (Uniswap, Arbitrum, Optimism, Aave, ENS)
- Tally + Discourse adapters
- Agents 2 & 3 run in parallel (async fan-out)
- High-stakes escalation to `mimo-100t`
- FastAPI dashboard: proposal list, recommendation detail, token usage charts
- **Exit criteria:** 100 proposals analyzed, <90s p50 latency, beta access for 5 delegates

### Phase 3 — GA (Weeks 7–10)
- 15+ DAOs, daily digest emails, webhook subscribers
- Delegate Q&A endpoint ("why did you recommend X?")
- Re-analysis triggers when forum activity changes materially
- Public read-only API with rate limiting
- **Exit criteria:** Sustained 1.5M tokens/day for 14 consecutive days

### Phase 4 — Scale (Weeks 11–14)
- Per-delegate personas (recommendation tuned by historical votes)
- Per-DAO knowledge base (constitution, prior parameters, treasury composition)
- Cross-DAO precedent search ("similar proposals in other DAOs")
- 30+ DAOs, 2M+ tokens/day sustained
- **Exit criteria:** 30-day rolling avg ≥ 2M tokens/day, ≥ 25 active delegates

---

## 8. Success Metrics

### 8.1 Token Metrics
- **Primary:** 2.0M tokens/day, 30-day rolling average, by Phase 3 close.
- Per-agent split within 10% of plan (Parser ≈ 22%, Impact ≈ 34%, Recommendation ≈ 44%).
- High-stakes escalation rate between 5% and 15% of runs (sanity check).

### 8.2 Accuracy Benchmarks
- **Vote-direction agreement:** ≥75% match with consensus of top-10 delegates on closed historical proposals (n=200 backtest).
- **Calldata decode accuracy:** ≥95% on a labeled set of 100 proposals.
- **Confidence calibration:** when confidence ≥0.8, agreement with consensus ≥85%; when ≤0.5, system recommends ABSTAIN.

### 8.3 User Metrics
- ≥25 active delegates by end of Phase 3 (active = ≥10 analyses/week).
- ≥1,000 proposal analyses served via API/dashboard per week.
- Median time-to-recommendation: <90s end-to-end.
- NPS ≥40 from delegate cohort.

### 8.4 System Metrics
- p99 pipeline latency <180s.
- API error rate <1% (excluding upstream MiMo outages).
- Test coverage ≥85% on agent modules; 100% on Pydantic schema modules.

---

## 9. Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **MiMo API outage** | Medium | High | Tenacity retries; circuit breaker; queue runs and replay; status page integration |
| **LLM hallucinated calldata** | Medium | High | Deterministic ABI decoder runs *before* LLM; LLM only gets pre-decoded calls, not raw bytes |
| **Schema drift in Snapshot/Tally** | Medium | Medium | Versioned adapter contracts; nightly smoke tests; one-week deprecation grace |
| **Token budget overrun** | Low | Medium | Per-agent and per-day caps enforced at SQLite layer; alerts at 80% |
| **Recommendation seen as authoritative** | High | High | UI labels every recommendation as advisory; always show dissenting view; surface confidence prominently |
| **Sybil/manipulated sentiment** | Medium | Medium | Bot score in `SentimentReport`; voting power weighting; surface concentration warnings |
| **Regulatory / jurisdictional** | Low | High | No custody, no execution — analysis only. Disclaimer surfaced on every recommendation. |
| **Test flakiness from mocked LLMs** | Medium | Low | Recorded fixtures (`respx`), no live network in CI, separate `nightly-live` job for real-API smoke |
| **Scaling beyond SQLite** | Low (Phase 1–3) | Medium | Migration path to Postgres documented; SQLite WAL handles 100s of concurrent runs |

---

## 10. Grant Application Narrative

### 10.1 Why this deserves MiMo tokens

DAO governance is one of the highest-leverage applications for an LLM grant: every dollar of analysis quality compounds into millions of dollars of treasury decisions. A *single* well-evaluated proposal in a major DAO can move $10M–$100M. The marginal value of a token spent here is unusually high.

GovernanceAI is also a **good fit for MiMo specifically**:

1. **Sustained, predictable consumption.** Governance never sleeps — proposals land daily, re-analysis happens on forum updates, delegates ask follow-ups. This isn't a bursty demo; it's a steady 2M tokens/day workload that exercises the API across short, medium, and long-context calls.
2. **Hybrid architecture exercises the API correctly.** We don't burn tokens on facts — vote counts and reactions stay deterministic. LLM tokens go to genuine reasoning (parsing, impact analysis, synthesis), which is what MiMo is built for and what the grant should fund.
3. **Auditable usage.** Every token is logged with `run_id`, agent, model, and outcome. We can produce per-DAO, per-delegate, per-week consumption reports for grant reviewers.

### 10.2 Ecosystem benefits

- **Voter participation lift.** Lowering the cost of informed voting from 30+ minutes to 30 seconds is the single biggest unlock for DAO participation. Even a 5-percentage-point lift in turnout would be field-changing.
- **Delegate accountability.** Recommendations come with structured rationales, so delegates can compare their reasoning publicly. This is a healthier governance feedback loop than Twitter threads.
- **Open dataset.** Anonymized parsed proposals and impact reports become a labeled corpus for future governance research — a public good funded by the grant.
- **Reference architecture.** The deterministic + LLM hybrid pattern, with Pydantic-typed contracts and per-agent token logging, generalizes to other multi-agent applications. We will publish the template.

### 10.3 Long-term vision

In two years, the question we want to answer is not *"did GovernanceAI agree with the delegates?"* but *"did GovernanceAI's reasoning improve the delegates' reasoning?"*

Concretely:

- **Year 1:** 30+ DAOs, 25+ active delegates, 2M+ tokens/day. The reference tool for any voter who takes governance seriously.
- **Year 2:** Per-delegate personas; cross-DAO precedent reasoning; pre-flight analysis for proposal authors (catch flaws before submission). Token consumption scales to 5–10M/day as personas multiply.
- **Year 3:** Governance simulation — *"if this proposal passes, what does the on-chain state look like in 90 days?"* — combining the existing pipeline with state-fork simulation. This is where MiMo's long-context capability becomes the differentiator: simulating downstream proposals that depend on the one being analyzed.

The grant pays for the unglamorous core: thousands of careful, typed, auditable LLM calls, every day, for everyone who shows up to vote.

---

*End of PRD.*


---

## Frontend (React Web Application)

### Tech Stack
| Layer | Technology |
|-------|-----------|
| Framework | Next.js 14 (App Router) |
| Language | TypeScript |
| Styling | Tailwind CSS + shadcn/ui |
| State | Zustand |
| Data Fetching | TanStack Query (React Query) |
| Charts | Recharts + D3.js |
| WebSocket | native WebSocket for real-time feeds |
| Build | Vite (for dev), Next.js (production) |

### Pages
| # | Page |
|---|------|
| 1 | Proposals Feed |
| 2 | Proposal Detail (AI summary + vote rec) |
| 3 | Delegate Dashboard |
| 4 | Voting History |
| 5 | Settings |

### Key Components
- `<ProposalCard />`
- `<VotingPowerChart />`
- `<AIRecommendation />`
- `<DelegateLeaderboard />`
- `<GovernanceTimeline />`

### API Integration
The React frontend connects to the FastAPI backend:
- REST endpoints for CRUD operations and historical data
- WebSocket for real-time streaming (alerts, live metrics)
- Authentication via JWT tokens

### Design System
- Dark theme (primary: slate-900, accent: brand color per project)
- Responsive: mobile-first, works on tablet and desktop
- Accessible: WCAG 2.1 AA compliant
- Animations: Framer Motion for transitions


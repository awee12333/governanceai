# GovernanceAI — UI/UX Design Document

**Version:** 1.0  
**Date:** 2026-05-22  
**Framework:** Next.js 14 + Tailwind CSS + shadcn/ui + Recharts  
**Domain:** DAO governance analysis and proposal evaluation

---

## 1. Design Identity

### 1.1 Brand

- **Name:** GovernanceAI
- **Icon:** Balance scale with AI brain
- **Tagline:** *Data-driven governance for decentralized organizations*

### 1.2 Color Palette

```css
:root {
  /* Primary — Civic Teal */
  --primary: #0D9488;           /* Teal — governance, balance */
  --primary-hover: #14B8A6;
  --primary-muted: #0F766E;
  --primary-light: #CCFBF1;

  /* Accent — Vote Gold */
  --accent: #EAB308;            /* Yellow — voting, decision */
  --accent-hover: #FACC15;
  --accent-muted: #CA8A04;

  /* Semantic — Proposal Status */
  --active: #2563EB;            /* Blue — voting active */
  --active-bg: #DBEAFE;
  --passed: #059669;            /* Green — proposal passed */
  --passed-bg: #D1FAE5;
  --rejected: #DC2626;          /* Red — proposal rejected */
  --rejected-bg: #FEE2E2;
  --pending: #6B7280;           /* Gray — pending execution */
  --pending-bg: #F3F4F6;

  /* Background */
  --bg-primary: #0F172A;
  --bg-secondary: #1E293B;
  --bg-tertiary: #334155;
  --text-primary: #F8FAFC;
  --text-secondary: #94A3B8;

  /* DAO Colors */
  --dao-uniswap: #FF007A;
  --dao-aave: #B6509E;
  --dao-compound: #00D395;
  --dao-maker: #1AAB9B;
  --dao-arbitrum: #28A0F0;
  --dao-optimism: #FF0420;
}
```

---

## 2. Layout Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  🏛️ GovernanceAI         DAOs: 18  Active: 42  ⚠️ 5 ending │
├────────────┬─────────────────────────────────────────────────┤
│ 📊 Overview│  Page Content Area                              │
│ 🏛️ DAOs    │                                                 │
│ 📜 Proposals│                                                │
│ 📊 Voting  │                                                 │
│ 💬 Sentiment│                                                │
│ 📋 Reports │                                                 │
│ ⚙️ Settings│                                                 │
├────────────┴─────────────────────────────────────────────────┤
│  Tracking 18 DAOs · 234 proposals analyzed · 1.2M tok/day   │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. Page Designs

### 3.1 Dashboard (`/`)

```
┌──────────────────────────────────────────────────────────────┐
│  📊 Governance Dashboard                     Last 30 days ▼ │
├────────┬────────┬────────┬────────┬──────────────────────────┤
│ DAOs   │Proposals│ Active │ Pass   │                          │
│Tracked │Analyzed│ Votes  │ Rate   │  Proposal Outcomes       │
│  18    │  234   │   42   │  67%   │  ┌─────────────────┐    │
│        │ ↑ 18%  │ ⚠️     │        │  │ ✅ Passed: 156  │    │
│        │        │        │        │  │ ❌ Rejected: 58  │    │
│        │        │        │        │  │ ⏳ Pending:  20  │    │
├────────┴────────┴────────┴────────┤  └─────────────────┘    │
│                                    │                          │
│  Voting Participation (30 days)    │  Top DAOs by Activity   │
│  ▁▂▃▅▇▆▅▃▂▁▂▃▅▇█▇▆▅▃▂▁          │  ┌─────────────────┐    │
│  ──────────────────────────        │  │ Uniswap    45   │    │
│  0%   25%   50%   75%   100%      │  │ Arbitrum   38   │    │
│                                    │  │ Aave       32   │    │
├────────────────────────────────────┤  │ Compound   28   │    │
│  Proposals Ending Soon             │  │ Maker      24   │    │
│  ┌─────────────────────────────┐   │  └─────────────────┘    │
│  │ ⏰ Uniswap: Fee Structure   │   │                          │
│  │ Ends: 6h · For: 78% · Quor.│   │  Sentiment Trend         │
│  ├─────────────────────────────┤   │  ┌─────────────────┐    │
│  │ ⏰ Aave: Risk Parameter     │   │  │ 👍 Positive: 62% │    │
│  │ Ends: 18h · For: 54% · Quor│   │  │ 👎 Negative: 23% │    │
│  └─────────────────────────────┘   │  │ 😐 Neutral:  15% │    │
│                                    │  └─────────────────┘    │
└────────────────────────────────────┴──────────────────────────┘
```

---

### 3.2 Proposals (`/proposals`)

```
┌──────────────────────────────────────────────────────────────┐
│  📜 Proposals              [DAO ▼] [Status ▼] [Sort ▼]     │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 📜 [Uniswap] UP-042: Protocol Fee Structure Change    │   │
│  │ Status: 🗳️ ACTIVE · Ends: 6 hours                     │   │
│  │ Proposer: 0x1a2b...3c4d · Created: 5 days ago        │   │
│  │                                                       │   │
│  │ Summary (AI-generated):                               │   │
│  │ "Proposal to enable protocol fee switch, directing    │   │
│  │  0.05% of swap fees to DAO treasury. Expected annual  │   │
│  │  revenue: $12M. Risk: Low liquidity impact."          │   │
│  │                                                       │   │
│  │ Voting:                                               │   │
│  │ For: ████████████████████████░░░░  78% (45M UNI)     │   │
│  │ Agn: ████░░░░░░░░░░░░░░░░░░░░░░░  12% (6.8M UNI)    │   │
│  │ Abstain: ██░░░░░░░░░░░░░░░░░░░░░  10% (5.7M UNI)    │   │
│  │ Quorum: ✅ Reached (51M / 40M required)               │   │
│  │                                                       │   │
│  │ AI Analysis: LIKELY TO PASS (confidence: 89%)         │   │
│  │ [View Full Analysis] [Vote Breakdown] [Forum Link]    │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 📜 [Aave] AIP-118: Risk Parameter Update             │   │
│  │ Status: 🗳️ ACTIVE · Ends: 18 hours                    │   │
│  │                                                       │   │
│  │ Summary: "Adjust LTV for wETH from 80% to 75% and    │   │
│  │ liquidation threshold from 82.5% to 78% to reduce    │   │
│  │ protocol risk exposure during high volatility."       │   │
│  │                                                       │   │
│  │ For: ██████████████░░░░░░░░░░░░░░  54%               │   │
│  │ AI Analysis: TOO CLOSE TO CALL (confidence: 52%)      │   │
│  │ [View Full Analysis]                                   │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

### 3.3 Voting Analysis (`/voting/:dao`)

```
┌──────────────────────────────────────────────────────────────┐
│  📊 Voting Analysis — Uniswap                               │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Voting Power Distribution                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Top Voters:                                           │   │
│  │ 1. a16z          │ 45M UNI (12%) │ Usually: For      │   │
│  │ 2. Paradigm      │ 38M UNI (10%) │ Usually: For      │   │
│  │ 3. Polychain     │ 22M UNI (6%)  │ Usually: Mixed    │   │
│  │ 4. a]ventures    │ 18M UNI (5%)  │ Usually: For      │   │
│  │ 5. Compound Labs │ 15M UNI (4%)  │ Usually: Abstain  │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Historical Voting Patterns                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 100│  ████  ████  ████  ████  ████                   │   │
│  │  75│  ████  ████  ████  ████  ████  ████             │   │
│  │  50│  ████  ████  ████  ████  ████  ████             │   │
│  │  25│  ████  ████  ████  ████  ████  ████             │   │
│  │   0└─────────────────────────────────────             │   │
│  │     P-38  P-39  P-40  P-41  P-42  P-43              │   │
│  │     ✅    ❌    ✅    ✅    ⏳    🗳️                  │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

### 3.4 Sentiment Analysis (`/sentiment`)

```
┌──────────────────────────────────────────────────────────────┐
│  💬 Community Sentiment                     [DAO ▼] [Time ▼]│
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Sentiment — UP-042 Fee Structure Change                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Overall: POSITIVE (72%)                               │   │
│  │                                                       │   │
│  │ Forum Posts: 156 analyzed                             │   │
│  │ 👍 Positive: 72% · 👎 Negative: 18% · 😐 Neutral: 10%│   │
│  │                                                       │   │
│  │ Key Arguments (AI-summarized):                        │   │
│  │ FOR:                                                  │   │
│  │ • "Long overdue, treasury needs sustainable revenue"  │   │
│  │ • "0.05% is minimal, won't affect user experience"    │   │
│  │ • "Competitors already have fee switches enabled"     │   │
│  │                                                       │   │
│  │ AGAINST:                                              │   │
│  │ • "Could drive volume to competitors"                 │   │
│  │ • "Need more data on liquidity impact"                │   │
│  │ • "Fee should be lower initially (0.02%)"            │   │
│  │                                                       │   │
│  │ Influencer Stance:                                    │   │
│  │ • @devtooligan: FOR · @sassal0x: FOR                 │   │
│  │ • @Cooopahtroopa: NEUTRAL · @baboring: AGAINST       │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## 4. Component Library

| Component | Description |
|-----------|-------------|
| `ProposalCard` | Proposal with status, voting bars, AI summary |
| `VoteBar` | Horizontal bar for/against/abstain |
| `DAOTab` | DAO selector with logo and name |
| `SentimentMeter` | Gauge showing positive/negative/neutral |
| `VoterTable` | Top voters with power and stance |
| `QuorumIndicator` | Progress toward quorum threshold |
| `AIAnalysisBadge` | Pass/fail/too-close prediction |
| `TimelineChart` | Voting progress over time |

---

## 5-9. Standard

**Colors:** Teal primary, gold accent, civic/balance theme  
**Responsive:** Mobile bottom tabs, tablet collapsed sidebar, desktop full  
**Accessibility:** WCAG AA, vote bars use patterns + color  
**Animations:** Vote bar fill (500ms), sentiment meter needle (300ms)  
**Stack:** Next.js, Tailwind, shadcn/ui, Recharts, Snapshot API, Tally API

---

*Design document generated for GovernanceAI — MiMo 100T Grant Application*


---

## Frontend Design (React/Next.js)

### Color Palette
- **Background**: `slate-950` (#020617) → `slate-900` (#0f172a)
- **Surface**: `slate-800` (#1e293b)
- **Border**: `slate-700` (#334155)
- **Text Primary**: `slate-50` (#f8fafc)
- **Text Secondary**: `slate-400` (#94a3b8)
- **Accent**: `blue-500` (#3b82f6)
- **Accent Hover**: `blue-400`
- **Success**: `green-500` (#22c55e)
- **Warning**: `amber-500` (#f59e0b)
- **Error**: `red-500` (#ef4444)

### Typography
- **Headings**: Inter (700, 600)
- **Body**: Inter (400)
- **Monospace**: JetBrains Mono (code, addresses, hashes)

### Layout
- **Sidebar**: 256px fixed, collapsible on mobile
- **Header**: 64px, sticky, contains search + notifications
- **Content**: fluid, max-w-7xl centered
- **Cards**: rounded-xl, border slate-700, shadow-lg

### Component Library (shadcn/ui)
- Button, Card, Table, Badge, Dialog, Tooltip
- Chart (Recharts wrapper), DataTable (TanStack Table)
- Toast notifications, Command palette (⌘K)

### Responsive Breakpoints
- Mobile: < 768px (sidebar hidden, stack layout)
- Tablet: 768-1024px (sidebar collapsed)
- Desktop: > 1024px (full layout)

### Real-time Updates
- WebSocket connection for live data feeds
- Optimistic UI updates
- Skeleton loading states
- Auto-reconnect with exponential backoff


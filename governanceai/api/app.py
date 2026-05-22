from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..db import get_db
from ..agents.proposal_collector import ProposalCollector

app = FastAPI(title="GovernanceAI API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/api/status")
def get_status():
    conn = get_db()
    analyses = conn.execute("SELECT COUNT(*) as c FROM analyses").fetchone()
    tokens = conn.execute("SELECT COALESCE(SUM(total_tokens),0) as t FROM token_usage").fetchone()
    return {"status": "healthy", "total_analyses": analyses["c"], "total_tokens": tokens["t"]}

@app.get("/api/proposals")
def get_proposals():
    collector = ProposalCollector()
    return {"proposals": [p.model_dump(mode="json") for p in collector.get_active_proposals()]}

@app.get("/api/analyses")
def get_analyses():
    conn = get_db()
    rows = conn.execute("SELECT * FROM analyses ORDER BY timestamp DESC LIMIT 20").fetchall()
    return {"analyses": [dict(r) for r in rows]}

@app.get("/api/analyses/{proposal_id}")
def get_analysis(proposal_id: str):
    conn = get_db()
    row = conn.execute("SELECT * FROM analyses WHERE proposal_id=? ORDER BY timestamp DESC LIMIT 1", (proposal_id,)).fetchone()
    if not row: return {"error": "not found"}
    return dict(row)

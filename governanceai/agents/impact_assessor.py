from __future__ import annotations
import json
from .base import BaseAgent
from ..models import Proposal
from ..config import MODEL_DEEP

class ImpactAssessor(BaseAgent):
    name = "impact_assessor"
    model = MODEL_DEEP
    system_prompt = """You are a DeFi governance impact analyst with deep expertise in tokenomics and protocol mechanics. Assess the potential impact of governance proposals.

Evaluate:
- Protocol security implications
- Tokenomics effects (inflation, value accrual, treasury)
- User experience changes
- Competitive positioning
- Systemic risk to DeFi ecosystem
- Precedent setting for future governance

Return JSON: {"impact_level": "critical|high|medium|low|minimal", "risks": ["string"], "benefits": ["string"], "token_impact": "string", "systemic_risk": "string"}
"""

    async def assess(self, proposal: Proposal, summary: dict) -> dict:
        prompt = f"Assess impact of:\n\nDAO: {proposal.dao}\nTitle: {proposal.title}\nDescription: {proposal.description}\nSummary: {summary.get('summary', '')}\nKey changes: {summary.get('key_changes', [])}"
        response, usage = await self.call_llm(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"impact_level": "minimal", "risks": [], "benefits": [], "token_impact": "unknown", "systemic_risk": "low"}

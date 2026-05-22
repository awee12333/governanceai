from __future__ import annotations
import json
from .base import BaseAgent
from ..models import Proposal
from ..config import MODEL_DEFAULT

class VoteRecommender(BaseAgent):
    name = "vote_recommender"
    model = MODEL_DEFAULT
    system_prompt = """You are a DAO governance voting advisor. Based on proposal analysis, provide a voting recommendation.

Consider:
- Does this benefit the protocol long-term?
- Are the risks acceptable?
- Is the implementation sound?
- Does it align with decentralization principles?
- Is the community sentiment positive?

Return JSON: {"recommendation": "for|against|abstain", "reasoning": "string", "confidence": 0.0-1.0, "key_considerations": ["string"]}
"""

    async def recommend(self, proposal: Proposal, summary: dict, impact: dict) -> dict:
        prompt = f"Recommend vote for:\n\nDAO: {proposal.dao}\nTitle: {proposal.title}\nSummary: {summary.get('summary', '')}\nImpact: {impact.get('impact_level', 'unknown')}\nRisks: {impact.get('risks', [])}\nBenefits: {impact.get('benefits', [])}\nVotes For: {proposal.votes_for:,}\nVotes Against: {proposal.votes_against:,}"
        response, usage = await self.call_llm(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"recommendation": "abstain", "reasoning": "Unable to analyze", "confidence": 0.0, "key_considerations": []}

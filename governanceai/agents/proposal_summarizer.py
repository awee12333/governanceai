from __future__ import annotations
import json
from .base import BaseAgent
from ..models import Proposal
from ..config import MODEL_DEFAULT

class ProposalSummarizer(BaseAgent):
    name = "proposal_summarizer"
    model = MODEL_DEFAULT
    system_prompt = """You are a DAO governance analyst. Summarize governance proposals clearly and concisely.

For each proposal, provide:
- A plain-English summary (2-3 sentences)
- Key changes being proposed
- Who benefits and who might be affected negatively

Return JSON: {"summary": "string", "key_changes": ["string"], "beneficiaries": ["string"], "affected_negatively": ["string"]}
"""

    async def summarize(self, proposal: Proposal) -> dict:
        prompt = f"Summarize this governance proposal:\n\nDAO: {proposal.dao}\nTitle: {proposal.title}\nDescription: {proposal.description}\nVotes For: {proposal.votes_for:,}\nVotes Against: {proposal.votes_against:,}"
        response, usage = await self.call_llm(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"summary": proposal.description, "key_changes": [], "beneficiaries": [], "affected_negatively": []}

from __future__ import annotations
import json
from .base import BaseAgent
from ..models import DelegateProfile
from ..config import MODEL_DEFAULT

class DelegateAnalyzer(BaseAgent):
    name = "delegate_analyzer"
    model = MODEL_DEFAULT
    system_prompt = """You are a DAO delegate performance analyst. Analyze delegate voting patterns and provide insights.

Return JSON: {"analysis": "string", "voting_pattern": "string", "alignment": "progressive|conservative|moderate", "reliability_score": 0.0-1.0}
"""

    SAMPLE_DELEGATES = [
        DelegateProfile(address="0xAaveWhale", dao="Aave", voting_power=580000, proposals_voted=45, alignment_score=0.78),
        DelegateProfile(address="0xUniGov", dao="Uniswap", voting_power=4200000, proposals_voted=32, alignment_score=0.65),
        DelegateProfile(address="0xCompGov", dao="Compound", voting_power=320000, proposals_voted=28, alignment_score=0.52),
    ]

    def get_delegates(self, dao: str) -> list[DelegateProfile]:
        return [d for d in self.SAMPLE_DELEGATES if d.dao.lower() == dao.lower()]

    async def analyze_delegate(self, delegate: DelegateProfile) -> dict:
        prompt = f"Analyze delegate {delegate.address} in {delegate.dao}:\nVoting power: {delegate.voting_power:,}\nProposals voted: {delegate.proposals_voted}\nAlignment: {delegate.alignment_score:.0%}"
        response, usage = await self.call_llm(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"analysis": "Unknown", "voting_pattern": "unknown", "alignment": "moderate", "reliability_score": 0.5}

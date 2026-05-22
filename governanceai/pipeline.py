from __future__ import annotations
import asyncio, uuid, json
from .agents.proposal_collector import ProposalCollector
from .agents.proposal_summarizer import ProposalSummarizer
from .agents.impact_assessor import ImpactAssessor
from .agents.vote_recommender import VoteRecommender
from .token_tracker import TokenTracker
from .models import ProposalAnalysis
from .db import get_db

class GovernancePipeline:
    def __init__(self, db_path: str | None = None):
        self.run_id = uuid.uuid4().hex[:16]
        self.db_path = db_path
        self.tracker = TokenTracker(self.run_id, db_path)

    async def analyze_proposal(self, proposal_id: str) -> ProposalAnalysis:
        collector = ProposalCollector()
        proposal = collector.get_proposal(proposal_id)
        if not proposal:
            return ProposalAnalysis(proposal_id=proposal_id, dao="unknown", summary=f"Proposal {proposal_id} not found")

        # Stage 1: Summarize (LLM)
        summarizer = ProposalSummarizer(tracker=self.tracker)
        try:
            summary = await summarizer.summarize(proposal)
        finally:
            await summarizer.close()

        # Stage 2: Impact + Recommendation (parallel LLM)
        assessor = ImpactAssessor(tracker=self.tracker)
        recommender = VoteRecommender(tracker=self.tracker)
        try:
            impact_result, vote_result = await asyncio.gather(
                assessor.assess(proposal, summary),
                recommender.recommend(proposal, summary, {}),
                return_exceptions=True,
            )
            if isinstance(impact_result, Exception):
                impact_result = {"impact_level": "minimal", "risks": [], "benefits": []}
            if isinstance(vote_result, Exception):
                vote_result = {"recommendation": "abstain", "reasoning": "Error"}
        finally:
            await assessor.close()
            await recommender.close()

        analysis = ProposalAnalysis(
            run_id=self.run_id,
            proposal_id=proposal_id,
            dao=proposal.dao,
            summary=summary.get("summary", ""),
            impact_level=impact_result.get("impact_level", "minimal"),
            recommendation=vote_result.get("recommendation", "abstain"),
            reasoning=vote_result.get("reasoning", ""),
            risks=impact_result.get("risks", []),
            benefits=impact_result.get("benefits", []),
            token_impact=impact_result.get("token_impact", ""),
        )
        self._persist(analysis)
        return analysis

    def _persist(self, analysis: ProposalAnalysis):
        conn = get_db(self.db_path)
        conn.execute("INSERT OR REPLACE INTO analyses (run_id,proposal_id,dao,summary,impact_level,recommendation,reasoning) VALUES (?,?,?,?,?,?,?)",
            (analysis.run_id, analysis.proposal_id, analysis.dao, analysis.summary, analysis.impact_level, analysis.recommendation, analysis.reasoning))
        conn.commit()

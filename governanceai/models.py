from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime
import uuid

VoteRecommendation = Literal["for", "against", "abstain"]
ImpactLevel = Literal["critical", "high", "medium", "low", "minimal"]

class Proposal(BaseModel):
    id: str
    dao: str
    title: str
    description: str = ""
    proposer: str = ""
    status: str = "active"  # active, passed, defeated, pending
    votes_for: int = 0
    votes_against: int = 0
    end_time: datetime | None = None

class ProposalAnalysis(BaseModel):
    run_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:16])
    proposal_id: str
    dao: str
    summary: str = ""
    impact_level: ImpactLevel = "minimal"
    recommendation: VoteRecommendation = "abstain"
    reasoning: str = ""
    risks: list[str] = []
    benefits: list[str] = []
    token_impact: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class DelegateProfile(BaseModel):
    address: str
    dao: str
    voting_power: float = 0.0
    proposals_voted: int = 0
    alignment_score: float = 0.5  # 0=always against, 1=always for

class TokenUsage(BaseModel):
    agent_name: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    model: str = ""

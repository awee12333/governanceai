from __future__ import annotations
from ..models import Proposal
from datetime import datetime, timedelta

class ProposalCollector:
    """Deterministic agent: collects governance proposals from DAOs."""
    name = "proposal_collector"

    SAMPLE_PROPOSALS = [
        Proposal(id="AAVE-123", dao="Aave", title="Increase USDC supply cap to 2B", description="Proposal to increase the USDC supply cap on Aave V3 Ethereum from 1.5B to 2B to meet growing demand.", proposer="0xAaveWhale", votes_for=580000, votes_against=120000),
        Proposal(id="UNI-45", dao="Uniswap", title="Deploy Uniswap V3 on Base", description="Deploy canonical Uniswap V3 contracts on Base L2 with standard fee tiers.", proposer="0xUniGov", votes_for=42000000, votes_against=8000000),
        Proposal(id="MKR-89", dao="MakerDAO", title="Onboard RWA-015 (US Treasury Bills)", description="Onboard a new Real World Asset vault backed by short-term US Treasury Bills with 100M DAI debt ceiling.", proposer="0xMakerRWA", votes_for=95000, votes_against=15000),
        Proposal(id="COMP-201", dao="Compound", title="Reduce COMP rewards by 30%", description="Gradually reduce COMP token distribution to borrowers and suppliers by 30% over 6 months.", proposer="0xCompGov", votes_for=320000, votes_against=280000),
        Proposal(id="ARB-67", dao="Arbitrum", title="Fund Gaming Catalyst Program (50M ARB)", description="Allocate 50M ARB tokens to fund gaming projects building on Arbitrum over 2 years.", proposer="0xArbDAO", votes_for=150000000, votes_against=45000000),
        Proposal(id="ENS-12", dao="ENS", title="Extend .eth registration to 10 years max", description="Allow users to register .eth names for up to 10 years instead of current 5 year maximum.", proposer="0xENSCore", votes_for=2500000, votes_against=500000),
    ]

    def get_active_proposals(self) -> list[Proposal]:
        return [p for p in self.SAMPLE_PROPOSALS if p.status == "active"]

    def get_proposal(self, proposal_id: str) -> Proposal | None:
        for p in self.SAMPLE_PROPOSALS:
            if p.id == proposal_id:
                return p
        return None

    def get_dao_proposals(self, dao: str) -> list[Proposal]:
        return [p for p in self.SAMPLE_PROPOSALS if p.dao.lower() == dao.lower()]

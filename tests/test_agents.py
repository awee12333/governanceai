import pytest, json, httpx, respx
from governanceai.agents.proposal_summarizer import ProposalSummarizer
from governanceai.agents.impact_assessor import ImpactAssessor
from governanceai.agents.vote_recommender import VoteRecommender
from governanceai.token_tracker import TokenTracker
from governanceai.models import Proposal

MOCK_SUMMARY = {"choices":[{"message":{"content":json.dumps({"summary":"Increase USDC cap","key_changes":["Cap 1.5B->2B"],"beneficiaries":["USDC suppliers"],"affected_negatively":[]})}}],"usage":{"prompt_tokens":500,"completion_tokens":120}}
MOCK_IMPACT = {"choices":[{"message":{"content":json.dumps({"impact_level":"medium","risks":["Concentration risk"],"benefits":["More liquidity"],"token_impact":"Neutral","systemic_risk":"low"})}}],"usage":{"prompt_tokens":600,"completion_tokens":150}}
MOCK_VOTE = {"choices":[{"message":{"content":json.dumps({"recommendation":"for","reasoning":"Benefits outweigh risks","confidence":0.8,"key_considerations":["Growing demand"]})}}],"usage":{"prompt_tokens":500,"completion_tokens":100}}

@pytest.fixture
def tracker(db_path):
    return TokenTracker("test", db_path)

@pytest.fixture
def sample_proposal():
    return Proposal(id="AAVE-123", dao="Aave", title="Increase USDC supply cap", description="Increase from 1.5B to 2B")

@pytest.mark.asyncio
class TestSummarizer:
    @respx.mock
    async def test_summarize(self, tracker, sample_proposal):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_SUMMARY))
        agent = ProposalSummarizer(tracker=tracker)
        result = await agent.summarize(sample_proposal)
        await agent.close()
        assert "summary" in result
        assert len(result["key_changes"]) >= 1

@pytest.mark.asyncio
class TestImpactAssessor:
    @respx.mock
    async def test_assess(self, tracker, sample_proposal):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_IMPACT))
        agent = ImpactAssessor(tracker=tracker)
        result = await agent.assess(sample_proposal, {"summary": "test"})
        await agent.close()
        assert result["impact_level"] == "medium"

@pytest.mark.asyncio
class TestVoteRecommender:
    @respx.mock
    async def test_recommend(self, tracker, sample_proposal):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_VOTE))
        agent = VoteRecommender(tracker=tracker)
        result = await agent.recommend(sample_proposal, {"summary": "test"}, {"impact_level": "medium"})
        await agent.close()
        assert result["recommendation"] == "for"

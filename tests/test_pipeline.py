import pytest, json, httpx, respx
from governanceai.pipeline import GovernancePipeline

MOCK_RESP = {"choices":[{"message":{"content":json.dumps({"summary":"Test","key_changes":[],"beneficiaries":[],"affected_negatively":[],"impact_level":"medium","risks":[],"benefits":[],"token_impact":"neutral","systemic_risk":"low","recommendation":"for","reasoning":"Good","confidence":0.8,"key_considerations":[]})}}],"usage":{"prompt_tokens":500,"completion_tokens":100}}

@pytest.mark.asyncio
class TestPipeline:
    @respx.mock
    async def test_analyze_proposal(self, db_path):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_RESP))
        pipeline = GovernancePipeline(db_path=db_path)
        result = await pipeline.analyze_proposal("AAVE-123")
        assert result.dao == "Aave"
        assert result.proposal_id == "AAVE-123"

    @respx.mock
    async def test_unknown_proposal(self, db_path):
        pipeline = GovernancePipeline(db_path=db_path)
        result = await pipeline.analyze_proposal("FAKE-999")
        assert "not found" in result.summary.lower()

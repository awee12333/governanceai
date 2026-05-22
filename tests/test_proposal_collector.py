from governanceai.agents.proposal_collector import ProposalCollector

class TestProposalCollector:
    def setup_method(self):
        self.collector = ProposalCollector()

    def test_get_active_proposals(self):
        proposals = self.collector.get_active_proposals()
        assert len(proposals) >= 6

    def test_get_proposal(self):
        p = self.collector.get_proposal("AAVE-123")
        assert p is not None
        assert p.dao == "Aave"

    def test_get_unknown_proposal(self):
        p = self.collector.get_proposal("FAKE-999")
        assert p is None

    def test_get_dao_proposals(self):
        ps = self.collector.get_dao_proposals("Aave")
        assert len(ps) >= 1
        assert all(p.dao == "Aave" for p in ps)

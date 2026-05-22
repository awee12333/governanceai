import pytest
from fastapi.testclient import TestClient
from governanceai.api.app import app

class TestAPI:
    def setup_method(self):
        self.client = TestClient(app)

    def test_status(self):
        resp = self.client.get("/api/status")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"

    def test_proposals(self):
        resp = self.client.get("/api/proposals")
        assert resp.status_code == 200
        assert len(resp.json()["proposals"]) >= 6

    def test_analyses(self):
        resp = self.client.get("/api/analyses")
        assert resp.status_code == 200

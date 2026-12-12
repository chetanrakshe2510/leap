"""
Test the API endpoints.
"""
import logging
import pytest
from fastapi.testclient import TestClient
from leap.api import create_app

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create the FastAPI app using the factory function
app = create_app()
client = TestClient(app)

@pytest.mark.skip(reason="Animation generation test is too slow for regular testing")
def test_animation_generation():
    """Test the animation generation endpoint - skipped for speed."""
    # This test is skipped because it takes too long and requires external services
    # The full animation generation flow is tested in the e2e tests
    pass

def test_api_health():
    """Test that the API is running by checking the system health endpoint."""
    response = client.get("/api/system/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_download_invalid_and_missing_job(monkeypatch):
    """Verify download route handles invalid UUIDs, pending jobs, and missing jobs cleanly."""
    bad_id = client.get("/api/animations/download/not-a-uuid")
    assert bad_id.status_code == 400

    # Local mock Supabase returns a synthetic pending job -> 400 not ready
    pending = client.get("/api/animations/download/00000000-0000-0000-0000-000000000000")
    assert pending.status_code == 400

    # When get_status raises ValueError -> 404 not found
    from leap.api.routes import animations as anim_routes

    async def raise_not_found(_job_id):
        raise ValueError("Job not found")

    monkeypatch.setattr(anim_routes.animation_service, "get_status", raise_not_found)
    missing = client.get("/api/animations/download/00000000-0000-0000-0000-000000000000")
    assert missing.status_code == 404


def test_creator_preview_status_endpoint():
    """Verify Creator preview status endpoint returns valid JSON (200) or 404 when absent."""
    response = client.get("/videos/render_status.json")
    assert response.status_code in (200, 404)
    if response.status_code == 200:
        assert "status" in response.json()

if __name__ == "__main__":
    logger.info("Starting API test...")
    test_animation_generation()
    test_api_health()
    logger.info("API test completed.")

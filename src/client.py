"""Client for interacting with the HTTP API."""

from fastapi.testclient import TestClient

from src.server import app
from src import constants as const


class ApiClient:
    """API client for compression tasks."""

    def __init__(self) -> None:
        """Initialize client with TestClient."""
        self.client = TestClient(app)

    def _headers(self) -> dict:
        return {
            "Content-Type": const.VALUE_JSON,
            "Accept": const.VALUE_JSON,
            "Accept-Language": const.VALUE_LANGUAGE_RU,
        }

    def individual_save(self, uid: int, data: dict) -> dict:
        """Save individual."""
        res = self.client.post(
            f"/api/individual-save/{uid}",
            headers=self._headers(),
            json=data,
        )
        return res.json()

    def individual_fetch(self) -> list:
        """Fetch individuals."""
        res = self.client.post(
            "/api/individual-fetch", headers=self._headers(), json={}
        )
        return res.json()

    def individual_discard(self, uid: int) -> dict:
        """Discard individual."""
        res = self.client.delete(
            f"/api/individual-discard/{uid}", headers=self._headers()
        )
        return res.json()

    def message_save(self, uid: int, data: dict) -> dict:
        """Save message."""
        res = self.client.post(
            f"/api/message-save/{uid}",
            headers=self._headers(),
            json=data,
        )
        return res.json()

    def message_discard(self, uid: int) -> dict:
        """Discard message."""
        res = self.client.delete(
            f"/api/message-discard/{uid}", headers=self._headers()
        )
        return res.json()

    def message_fetch(self, individual_id: int) -> list:
        """Fetch messages."""
        res = self.client.post(
            f"/api/message-fetch/{individual_id}",
            headers=self._headers(),
            json={},
        )
        return res.json()

    def reply_fetch(self, message_id: int) -> list:
        """Fetch replies."""
        res = self.client.post(
            f"/api/reply-fetch/{message_id}",
            headers=self._headers(),
            json={},
        )
        return res.json()

    def report_fetch(self) -> list:
        """Fetch report."""
        res = self.client.post(
            "/api/report-fetch", headers=self._headers(), json={}
        )
        return res.json()

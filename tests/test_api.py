"""Model-based tests for HTTP API."""

from hypothesis import strategies as st
from hypothesis import settings
from hypothesis.stateful import RuleBasedStateMachine, rule
from fastapi.testclient import TestClient
from src.server import app
from src import constants as const


class ApiStateMachine(RuleBasedStateMachine):
    """State machine for API testing."""

    def __init__(self) -> None:
        super().__init__()
        self.client = TestClient(app)

    def _headers(self) -> dict:
        return {
            "Content-Type": const.VALUE_JSON,
            "Accept": const.VALUE_JSON,
            "Accept-Language": const.VALUE_LANGUAGE_RU,
        }

    @rule(uid=st.integers(min_value=1, max_value=100))
    def add_individual(self, uid: int) -> None:
        res = self.client.post(
            f"/api/individual-save/{uid}",
            headers=self._headers(),
            json={"datetime": 1700000000},
        )
        assert res.status_code == const.HTTP_OK

    @rule()
    def fetch_individuals(self) -> None:
        res = self.client.post(
            "/api/individual-fetch", headers=self._headers(), json={}
        )
        assert res.status_code == const.HTTP_OK
        assert isinstance(res.json(), list)

    @rule(uid=st.integers(min_value=1, max_value=100))
    def add_message(self, uid: int) -> None:
        res = self.client.post(
            f"/api/message-save/{uid}",
            headers=self._headers(),
            json={"parameter": "examples/input_1.txt", "session": 1},
        )
        assert res.status_code == const.HTTP_OK

    @rule()
    def fetch_messages(self) -> None:
        res = self.client.post(
            "/api/message-fetch/1", headers=self._headers(), json={}
        )
        assert res.status_code == const.HTTP_OK
        assert isinstance(res.json(), list)

    @rule()
    def fetch_report(self) -> None:
        res = self.client.post(
            "/api/report-fetch", headers=self._headers(), json={}
        )
        assert res.status_code == const.HTTP_OK
        assert isinstance(res.json(), list)


TestApi = ApiStateMachine.TestCase
TestApi.settings = settings(max_examples=10)

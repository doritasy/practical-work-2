"""Model-based tests for HTTP API."""

from hypothesis import strategies as st
from hypothesis import settings
from hypothesis.stateful import (
    RuleBasedStateMachine, rule, invariant, run_state_machine_as_test
)
from src.client import ApiClient
from src.db import SessionLocal, Individual, Message, Reply


class ApiStateMachine(RuleBasedStateMachine):
    """State machine for API testing with model."""

    def __init__(self) -> None:
        super().__init__()
        with SessionLocal() as db:
            db.query(Individual).delete()
            db.query(Message).delete()
            db.query(Reply).delete()
            db.commit()
        self.client = ApiClient()
        self.model = {}

    @rule(uid=st.integers(min_value=1, max_value=50))
    def add_individual(self, uid: int) -> None:
        data = {"datetime": 1700000000, "locale": "ru"}
        self.client.individual_save(uid, data)
        self.model[uid] = 1700000000

    @rule(uid=st.integers(min_value=1, max_value=50))
    def pop_individual(self, uid: int) -> None:
        self.client.individual_discard(uid)
        if uid in self.model:
            del self.model[uid]

    @rule(uid=st.integers(min_value=1, max_value=50))
    def add_message(self, uid: int) -> None:
        data = {"datetime": 1700000000, "parameter": "file.gz", "session": 1}
        self.client.message_save(uid, data)

    @rule(uid=st.integers(min_value=1, max_value=50))
    def pop_message(self, uid: int) -> None:
        self.client.message_discard(uid)

    @rule()
    def fetch_messages(self) -> None:
        self.client.message_fetch(1)

    @rule()
    def fetch_replies(self) -> None:
        self.client.reply_fetch(1)

    @rule()
    def fetch_report(self) -> None:
        self.client.report_fetch()

    @invariant()
    def check_individuals(self) -> None:
        actual = self.client.individual_fetch()
        actual_dict = {item["uid"]: item["datetime"] for item in actual}
        assert actual_dict == self.model


TestApi = ApiStateMachine.TestCase
TestApi.settings = settings(max_examples=20, stateful_step_count=10)


if __name__ == "__main__":
    run_state_machine_as_test(ApiStateMachine)

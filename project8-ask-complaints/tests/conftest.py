import pytest

from proof.answer import Engine


@pytest.fixture(scope="session")
def engine():
    return Engine()


class FakeLLM:
    """Gives prepared replies, so the tests need no key and no internet."""

    ready = True

    def __init__(self, *replies):
        self.replies, self.prompts = list(replies), []

    def ask_json(self, system, user, name, schema):
        self.prompts.append(user)
        return self.replies.pop(0)


def plan(kind="numbers", **fields):
    return {"kind": kind, "reading": "r", "sql": "", "search_words": "", "bank": "", "product": "",
            "start_date": "", "end_date": "", **fields}

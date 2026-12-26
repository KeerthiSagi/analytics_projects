import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = json.loads((ROOT / "data" / "examples.json").read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def no_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)


@pytest.mark.parametrize("view", ["ask", "accuracy", "about"])
def test_page_renders(view):
    app = AppTest.from_file(str(ROOT / "views" / f"{view}.py"), default_timeout=60).run()
    assert not app.exception
    assert app.title


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda e: e["question"])
def test_every_example_works_without_a_key(example):
    app = AppTest.from_file(str(ROOT / "app_ask.py"), default_timeout=60).run()
    app.button_group(key="example").set_value(example["question"]).run()
    assert not app.exception
    assert app.subheader[0].value == example["question"]
    if example["kind"] == "numbers":
        assert app.code[0].value == example["sql"]


def test_questions_are_off_without_a_key():
    app = AppTest.from_file(str(ROOT / "app_ask.py"), default_timeout=60).run()
    assert app.text_input[0].disabled

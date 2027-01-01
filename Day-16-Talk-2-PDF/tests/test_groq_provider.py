from types import SimpleNamespace

import pytest

from src.llm.provider_factory import create_llm_provider


class FakeSession:
    def post(self, url, **kwargs):
        self.last = kwargs
        return SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"choices": [{"message": {"content": " Hi "}}]},
        )


def test_groq_generation():
    session = FakeSession()
    llm = create_llm_provider("groq", api_key="k", session=session)

    assert llm.generate("Q", system_instruction="S") == "Hi"
    assert session.last["json"]["messages"][0] == {"role": "system", "content": "S"}


def test_groq_missing_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ValueError):
        create_llm_provider("groq")

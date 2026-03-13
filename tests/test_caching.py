from agents.runner import _cache_key, _LLM_VALID_CACHE


def test_cache_key_same_inputs_same_key():
    _LLM_VALID_CACHE.clear()
    key1 = _cache_key(
        prompt="What is the cause?",
        model="qwen2.5:1.5b-instruct",
        temperature=0.0,
        max_tokens=100,
    )
    key2 = _cache_key(
        prompt="What is the cause?",
        model="qwen2.5:1.5b-instruct",
        temperature=0.0,
        max_tokens=100,
    )

    assert key1 == key2
    

from agents.runner import _cache_key, _cache_get, _cache_set


def test_cache_set_then_get():
    _LLM_VALID_CACHE.clear()
    key = _cache_key(
        prompt="What is the cause?",
        model="qwen2.5:1.5b-instruct",
        temperature=0.0,
        max_tokens=100,
    )

    raw = '{"cause":"Manufacturing","confidence":0.9,"source":"doc1.pdf"}'
    _cache_set(key=key, raw=raw, ttl_s=300)

    cached = _cache_get(key)

    assert cached == raw
    
import time
from agents.runner import _cache_key, _cache_get, _cache_set


def test_cache_expired_returns_none():
    _LLM_VALID_CACHE.clear()
    key = _cache_key(
        prompt="What is the cause?",
        model="qwen2.5:1.5b-instruct",
        temperature=0.0,
        max_tokens=100,
    )

    raw = '{"cause":"Manufacturing","confidence":0.9,"source":"doc1.pdf"}'
    _cache_set(key=key, raw=raw, ttl_s=1)

    time.sleep(1.2)

    cached = _cache_get(key)

    assert cached is None
    
from agents import runner


def test_run_agent_uses_cache(monkeypatch):
    _LLM_VALID_CACHE.clear()
    calls = {"count": 0}

    def fake_llm_answer(prompt: str, domain: str, logger=None) -> str:
        calls["count"] += 1
        return '{"cause":"Manufacturing","confidence":0.9,"source":"doc1.pdf"}'

    def fake_similarity_check(query: str):
        return []

    def fake_make_blocks(hits, logger=None):
        return "dummy context"

    def fake_make_prompt(query: str, block: str, domain: str, logger=None):
        return f"Question: {query}\nContext: {block}"

    monkeypatch.setattr(runner, "llm_answer", fake_llm_answer)
    monkeypatch.setattr(runner, "similarity_check", fake_similarity_check)
    monkeypatch.setattr(runner, "make_blocks", fake_make_blocks)
    monkeypatch.setattr(runner, "make_prompt", fake_make_prompt)

    answer1 = runner.run_agent(
        query="What is the cause of shortage according to the document?",
        domain="medical",
        max_iter=1,
    )

    answer2 = runner.run_agent(
        query="What is the cause of shortage according to the document?",
        domain="medical",
        max_iter=1,
    )

    assert answer1 == answer2
    assert calls["count"] == 1
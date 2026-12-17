"""LM Studio payloads: loaded context, and content separate from reasoning."""

import pytest

from welcomebot.completion_reader import read_completion
from welcomebot.llm_response_error import LlmResponseError
from welcomebot.model_load_parser import parse_model_load


def test_loaded_context_is_read_for_the_configured_model() -> None:
    payload = """
    {"data":[
      {"id":"other","state":"not-loaded"},
      {"id":"guide","state":"loaded","loaded_context_length":64000}
    ]}
    """
    state = parse_model_load(payload, "guide")
    assert state.found
    assert state.loaded
    assert state.context_tokens == 64000


def test_missing_model_is_not_loaded() -> None:
    state = parse_model_load('{"data":[]}', "guide")
    assert not state.found
    assert not state.loaded


def test_assistant_content_ignores_reasoning_channel() -> None:
    payload = """
    {"choices":[{"message":{
      "content":"{\\"ok\\": true}",
      "reasoning_content":"Je réfléchis longtemps."
    }, "finish_reason":"stop"}]}
    """
    assert read_completion(payload).content == '{"ok": true}'


def test_missing_finish_reason_is_rejected() -> None:
    payload = '{"choices":[{"message":{"content":"{}"}}]}'
    with pytest.raises(LlmResponseError):
        read_completion(payload)

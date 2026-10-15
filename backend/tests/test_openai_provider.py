"""Dependency-free checks for GPT-5.6 / GPT-6 Chat Completions compatibility."""

import json
from types import SimpleNamespace

from agents.providers.base import Message, TextPart, ToolDecl, ToolParam
from agents.providers.openai_provider import OpenAIProvider


class _FakeCompletions:
    def __init__(self) -> None:
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if kwargs.get("stream"):
            chunk = SimpleNamespace(
                choices=[SimpleNamespace(delta=SimpleNamespace(content="OK"))]
            )
            return iter([chunk])
        if "response_format" in kwargs:
            message = SimpleNamespace(content=json.dumps({"status": "OK"}), tool_calls=[])
        elif "tools" in kwargs:
            function = SimpleNamespace(name="echo_value", arguments='{"value":"Luna"}')
            tool_call = SimpleNamespace(type="function", id="call_1", function=function)
            message = SimpleNamespace(content="", tool_calls=[tool_call])
        else:
            message = SimpleNamespace(content="OK", tool_calls=[])
        choice = SimpleNamespace(message=message, finish_reason="stop")
        return SimpleNamespace(choices=[choice])


def _provider(model: str) -> tuple[OpenAIProvider, _FakeCompletions]:
    completions = _FakeCompletions()
    provider = OpenAIProvider.__new__(OpenAIProvider)
    provider._model = model
    provider._client = SimpleNamespace(
        chat=SimpleNamespace(completions=completions)
    )
    return provider, completions


def _message(text: str = "Return OK") -> list[Message]:
    return [Message(role="user", parts=[TextPart(text)])]


def _tool() -> ToolDecl:
    return ToolDecl(
        name="echo_value",
        description="Return the supplied value.",
        params=[ToolParam(name="value", type="string")],
        required=["value"],
    )


_REASONING_MODELS = ("gpt-6-luna", "gpt-5.6-luna")


def check_reasoning_tool_parameters(model: str) -> None:
    provider, completions = _provider(model)
    result = provider.generate(
        messages=_message("Call echo_value"),
        system="Use the tool.",
        tools=[_tool()],
        temperature=0.7,
        max_tokens=64,
    )
    kwargs = completions.calls[-1]
    assert kwargs["max_completion_tokens"] == 64
    assert "max_tokens" not in kwargs
    assert "temperature" not in kwargs
    assert kwargs["reasoning_effort"] == "none"
    assert result.function_calls[0].args == {"value": "Luna"}


def check_reasoning_text_parameters(model: str) -> None:
    provider, completions = _provider(model)
    result = provider.generate(
        messages=_message(),
        system="Return text.",
        temperature=0.7,
        max_tokens=32,
    )
    kwargs = completions.calls[-1]
    assert result.text == "OK"
    assert kwargs["max_completion_tokens"] == 32
    assert "temperature" not in kwargs
    assert "reasoning_effort" not in kwargs


def check_reasoning_stream_and_json_parameters(model: str) -> None:
    provider, completions = _provider(model)
    streamed = "".join(provider.stream(
        messages=_message(),
        system="Return text.",
        temperature=0.7,
        max_tokens=48,
    ))
    stream_kwargs = completions.calls[-1]
    assert streamed == "OK"
    assert stream_kwargs["max_completion_tokens"] == 48
    assert "temperature" not in stream_kwargs

    schema = {
        "type": "object",
        "properties": {"status": {"type": "string"}},
        "required": ["status"],
    }
    payload = json.loads(provider.generate_json(
        messages=_message(),
        system="Return JSON.",
        schema=schema,
        temperature=0.0,
    ))
    json_kwargs = completions.calls[-1]
    assert payload == {"status": "OK"}
    assert "temperature" not in json_kwargs
    assert json_kwargs["response_format"]["type"] == "json_schema"


def check_older_model_keeps_temperature() -> None:
    provider, completions = _provider("gpt-5.4-nano")
    provider.generate(
        messages=_message("Call echo_value"),
        system="Use the tool.",
        tools=[_tool()],
        temperature=0.7,
        max_tokens=64,
    )
    kwargs = completions.calls[-1]
    assert kwargs["temperature"] == 0.7
    assert kwargs["max_completion_tokens"] == 64
    assert "reasoning_effort" not in kwargs


_MODEL_CHECKS = [
    check_reasoning_tool_parameters,
    check_reasoning_text_parameters,
    check_reasoning_stream_and_json_parameters,
]

_CHECKS = [
    check_older_model_keeps_temperature,
]


def main() -> None:
    count = 0
    for model in _REASONING_MODELS:
        for check in _MODEL_CHECKS:
            check(model)
            count += 1
            print(f"PASS: {check.__name__}[{model}]")
    for check in _CHECKS:
        check()
        count += 1
        print(f"PASS: {check.__name__}")
    print(f"ALL {count} OPENAI-PROVIDER CHECKS PASSED")


if __name__ == "__main__":
    main()

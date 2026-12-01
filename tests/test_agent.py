"""Agent loop tests with a fake Claude client, so they run without an API key."""

from types import SimpleNamespace

from cancer_qa.agent import REFUSAL_PREFIX, Agent, parse_sources


def text_block(text):
    return SimpleNamespace(type="text", text=text)


def tool_block(tool_id, name, tool_input):
    return SimpleNamespace(type="tool_use", id=tool_id, name=name, input=tool_input)


class FakeClient:
    """Returns scripted responses in order and records every request."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.requests = []
        self.messages = self

    def create(self, **kwargs):
        self.requests.append(kwargs)
        return self._responses.pop(0)


def test_agent_searches_then_answers_with_sources(executor):
    client = FakeClient([
        SimpleNamespace(stop_reason="tool_use", content=[tool_block("t1", "search_documents", {"query": "PARP inhibitors"})]),
        SimpleNamespace(stop_reason="end_turn", content=[text_block("PARP inhibitors exploit failed DNA repair.\nSources: 05_brca1_brca2")]),
    ])
    answer = Agent(client, executor).ask("How do PARP inhibitors work?")
    assert answer.sources == ["05_brca1_brca2"]
    assert not answer.refused
    assert answer.tool_calls == [{"tool": "search_documents", "input": {"query": "PARP inhibitors"}}]
    # The tool result was sent back to Claude in the second request.
    tool_result = client.requests[1]["messages"][-1]["content"][0]
    assert tool_result["type"] == "tool_result" and "05_brca1_brca2" in tool_result["content"]


def test_agent_reports_refusal(executor):
    client = FakeClient([
        SimpleNamespace(stop_reason="end_turn", content=[text_block(f"{REFUSAL_PREFIX} The library covers cancer genomics.\nSources: none")]),
    ])
    answer = Agent(client, executor).ask("Who won the World Cup?")
    assert answer.refused and answer.sources == []


def test_agent_stops_after_max_steps(executor):
    looping = SimpleNamespace(stop_reason="tool_use", content=[tool_block("t", "search_documents", {"query": "x"})])
    answer = Agent(FakeClient([looping] * 3), executor, max_steps=3).ask("anything")
    assert answer.refused and answer.steps == 3


def test_parse_sources_ignores_made_up_ids():
    text = "Answer.\nSources: 02_tp53, 99_invented_doc"
    assert parse_sources(text, {"02_tp53", "03_kras"}) == ["02_tp53"]

from app.llm.deepseek_tool_planner import DeepSeekToolPlanner
from app.orchestration.workflow import ChangeGuardWorkflow
from app.tools.manufacturing_tools import ManufacturingTools


def test_dynamic_planner_ignores_untrusted_tool_arguments(monkeypatch):
    tools = ManufacturingTools()
    change = ChangeGuardWorkflow().interpreter.run("EC-1012")[0]
    planner = DeepSeekToolPlanner(tools, api_key="test-key")

    responses = iter([
        {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{
                        "id": "call-1",
                        "type": "function",
                        "function": {
                            "name": "get_inventory",
                            "arguments": '{"tenant_id":"OTHER-COMPANY","part_number":"WRONG-PART"}',
                        },
                    }],
                }
            }]
        },
        {"choices": [{"message": {"role": "assistant", "content": "Evidence collected."}}]},
    ])
    monkeypatch.setattr(planner, "_post", lambda payload: next(responses))

    result = planner.plan(change)
    assert result.selected_tools == ["get_inventory"]
    tool_observation = next(x for x in result.transcript if x.get("tool") == "get_inventory")
    assert tool_observation["result_count"] == 1


def test_dynamic_planner_never_exposes_write_tools():
    names = {x["function"]["name"] for x in DeepSeekToolPlanner._tool_specs()}
    assert names == {
        "where_used",
        "get_inventory",
        "get_purchase_orders",
        "get_work_orders",
        "get_quality_docs",
        "get_substitution_rules",
    }
    assert not any(word in name for name in names for word in ("update", "write", "approve", "release", "delete"))

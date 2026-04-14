import sys
import types

sys.modules.setdefault("dotenv", types.SimpleNamespace(load_dotenv=lambda *args, **kwargs: None))

from gateway.run import GatewayRunner


def test_reasoning_config_for_turn_keeps_base_when_route_has_no_override():
    base = {"enabled": True, "effort": "medium"}
    assert GatewayRunner._reasoning_config_for_turn(base, {"routing_reason": "primary_turn"}) == base


def test_reasoning_config_for_turn_applies_route_override():
    base = {"enabled": True, "effort": "medium"}
    result = GatewayRunner._reasoning_config_for_turn(base, {"reasoning_effort": "high"})
    assert result == {"enabled": True, "effort": "high"}


def test_reasoning_config_for_turn_allows_disabling_reasoning():
    base = {"enabled": True, "effort": "medium"}
    result = GatewayRunner._reasoning_config_for_turn(base, {"reasoning_effort": "none"})
    assert result == {"enabled": False}

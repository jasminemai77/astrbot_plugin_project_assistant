from pathlib import Path

from main import (
    append_memory,
    bottle_stats,
    format_memory_context,
    load_memory,
    normalize_config,
    pick_bottle,
    throw_bottle,
)


def test_memory_round_trip(tmp_path: Path) -> None:
    memory_file = tmp_path / "project_memory.json"

    append_memory("确定下周五前完成登录页", memory_file, "Alice")

    items = load_memory(memory_file)
    assert len(items) == 1
    assert items[0]["content"] == "确定下周五前完成登录页"
    assert items[0]["author"] == "Alice"
    assert "Alice" in format_memory_context(items)


def test_load_memory_returns_empty_for_missing_or_invalid_file(tmp_path: Path) -> None:
    assert load_memory(tmp_path / "missing.json") == []

    invalid_file = tmp_path / "invalid.json"
    invalid_file.write_text("{bad json", encoding="utf-8")
    assert load_memory(invalid_file) == []


def test_normalize_config_uses_defaults() -> None:
    config = normalize_config({"max_context_messages": "5"})

    assert config["default_language"] == "简体中文"
    assert config["max_context_messages"] == 5
    assert config["enable_drift_bottle"] is True


def test_drift_bottle_round_trip(tmp_path: Path) -> None:
    bottle_file = tmp_path / "drift_bottles.json"

    throw_bottle("今天记得写周报", bottle_file, "Alice")
    picked = pick_bottle(bottle_file)

    assert picked is not None
    assert picked["content"] == "今天记得写周报"
    assert bottle_stats(bottle_file) == {"total": 1, "picked_total": 1}

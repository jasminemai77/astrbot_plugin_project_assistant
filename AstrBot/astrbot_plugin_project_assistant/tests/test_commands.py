import pytest

from main import HELP_TEXT, build_prompt, command_missing_text


def test_help_text_lists_commands() -> None:
    assert "/项目帮助" in HELP_TEXT
    assert "/项目记录" in HELP_TEXT
    assert "/项目问" in HELP_TEXT


def test_missing_text_message_mentions_command() -> None:
    assert command_missing_text("/项目任务") == "请在 /项目任务 后补充内容。"


def test_build_prompt_contains_task_input_and_memory() -> None:
    prompt = build_prompt(
        "任务拆分",
        "做一个 GitHub 发布流程",
        {"default_language": "简体中文"},
        [{"content": "仓库名是 demo", "author": "Bob", "created_at": "2026-06-26"}],
    )

    assert "任务拆分" in prompt
    assert "做一个 GitHub 发布流程" in prompt
    assert "仓库名是 demo" in prompt
    assert "不编造负责人" in prompt

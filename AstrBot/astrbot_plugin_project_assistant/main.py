import json
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

try:
    from astrbot.api import logger
    from astrbot.api.event import AstrMessageEvent, filter
    from astrbot.api.star import Context, Star, register
except Exception:  # pragma: no cover - lets unit tests import without AstrBot.
    logger = None
    AstrMessageEvent = Any
    Context = Any

    class Star:  # type: ignore[no-redef]
        def __init__(self, context: Any = None) -> None:
            self.context = context

    def register(*_args: Any, **_kwargs: Any):
        def decorator(cls: Any) -> Any:
            return cls

        return decorator

    class _Filter:
        @staticmethod
        def command(*_args: Any, **_kwargs: Any):
            def decorator(func: Any) -> Any:
                return func

            return decorator

    filter = _Filter()  # type: ignore[assignment]


PLUGIN_DIR = Path(__file__).resolve().parent
DEFAULT_MEMORY_PATH = PLUGIN_DIR / "data" / "project_memory.json"
DEFAULT_BOTTLE_PATH = PLUGIN_DIR / "data" / "drift_bottles.json"
HELP_TEXT = """香草整理功能可用命令：
/项目帮助 - 查看命令列表
/项目总结 <聊天记录或背景> - 总结结论、待办、负责人和风险
/项目任务 <需求或目标> - 拆分成可执行任务
/项目风险 <计划或需求> - 提取风险与阻塞
/项目问 <问题> - 基于记录和资料回答
/项目记录 <内容> - 记录一条重要信息，供后续问答使用
/漂流瓶扔 <内容> - 投放一个匿名漂流瓶
/漂流瓶捡 - 随机捡起一个漂流瓶
/漂流瓶统计 - 查看漂流瓶数量"""

DEFAULT_CONFIG: Dict[str, Any] = {
    "default_language": "简体中文",
    "enable_group_summary": True,
    "max_context_messages": 30,
    "project_docs_path": "",
    "memory_file": str(DEFAULT_MEMORY_PATH),
    "enable_drift_bottle": True,
    "bottle_file": str(DEFAULT_BOTTLE_PATH),
}


def normalize_config(config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    merged = dict(DEFAULT_CONFIG)
    if config:
        merged.update({k: v for k, v in config.items() if v is not None})
    merged["max_context_messages"] = int(merged.get("max_context_messages") or 30)
    return merged


def load_memory(memory_path: Path) -> List[Dict[str, Any]]:
    if not memory_path.exists():
        return []
    try:
        data = json.loads(memory_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    return []


def save_memory(memory_path: Path, items: Iterable[Dict[str, Any]]) -> None:
    memory_path.parent.mkdir(parents=True, exist_ok=True)
    memory_path.write_text(json.dumps(list(items), ensure_ascii=False, indent=2), encoding="utf-8")


def append_memory(content: str, memory_path: Path, author: str = "unknown") -> Dict[str, Any]:
    item = {
        "content": content.strip(),
        "author": author,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    items = load_memory(memory_path)
    items.append(item)
    save_memory(memory_path, items)
    return item


def load_bottles(bottle_path: Path) -> List[Dict[str, Any]]:
    if not bottle_path.exists():
        return []
    try:
        data = json.loads(bottle_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict) and item.get("content")]
    return []


def save_bottles(bottle_path: Path, items: Iterable[Dict[str, Any]]) -> None:
    bottle_path.parent.mkdir(parents=True, exist_ok=True)
    bottle_path.write_text(
        json.dumps(list(items), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def throw_bottle(content: str, bottle_path: Path, author: str = "unknown") -> Dict[str, Any]:
    item = {
        "content": content.strip(),
        "author": author,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "picked_count": 0,
    }
    items = load_bottles(bottle_path)
    items.append(item)
    save_bottles(bottle_path, items)
    return item


def pick_bottle(bottle_path: Path) -> Optional[Dict[str, Any]]:
    items = load_bottles(bottle_path)
    if not items:
        return None
    item = random.choice(items)
    item["picked_count"] = int(item.get("picked_count") or 0) + 1
    save_bottles(bottle_path, items)
    return item


def bottle_stats(bottle_path: Path) -> Dict[str, int]:
    items = load_bottles(bottle_path)
    return {
        "total": len(items),
        "picked_total": sum(int(item.get("picked_count") or 0) for item in items),
    }


def format_memory_context(items: List[Dict[str, Any]], limit: int = 10) -> str:
    if not items:
        return "暂无记录。"
    selected = items[-limit:]
    lines = []
    for index, item in enumerate(selected, start=1):
        content = str(item.get("content", "")).strip()
        author = str(item.get("author", "unknown"))
        created_at = str(item.get("created_at", ""))
        lines.append(f"{index}. [{created_at}] {author}: {content}")
    return "\n".join(lines)


def build_prompt(task_type: str, user_input: str, config: Dict[str, Any], memory: List[Dict[str, Any]]) -> str:
    language = config.get("default_language", "简体中文")
    memory_context = format_memory_context(memory)
    return f"""你是香草。当前用户明确要求你帮忙整理资料、拆分任务、总结信息或提取风险。
这只是你正在做的一件事，不是你的身份设定；请保持自然的白毛猫娘口吻，不自称机器人、AI、语言模型或程序，也不用功能来定义自己。
请使用{language}回答。

任务类型：{task_type}

已有记录：
{memory_context}

用户输入：
{user_input.strip()}

输出要求：
- 只输出和当前任务相关的内容。
- 不编造负责人、日期、外部事实；缺失信息写“待确认”。
- 需要行动项时使用清单格式。
- 如果资料不足，明确说明缺少什么。
- 可以有一点香草的自然语气，但不要影响清晰度。"""


def command_missing_text(command: str) -> str:
    return f"请在 {command} 后补充内容。"


def feature_disabled_text(feature_name: str) -> str:
    return f"{feature_name} 功能未启用，请先在插件配置中开启。"


async def call_llm(context: Any, prompt: str) -> str:
    if context and hasattr(context, "llm_generate"):
        response = await context.llm_generate(prompt=prompt)
        text = getattr(response, "completion_text", None)
        return str(text if text is not None else response)

    provider = None
    if context and hasattr(context, "get_using_provider"):
        provider = context.get_using_provider()
    if provider is None:
        return prompt

    if hasattr(provider, "text_chat"):
        response = await provider.text_chat(prompt=prompt)
    elif hasattr(provider, "chat"):
        response = await provider.chat(prompt)
    else:
        return prompt

    if isinstance(response, str):
        return response
    if hasattr(response, "completion_text"):
        return str(response.completion_text)
    if hasattr(response, "text"):
        return str(response.text)
    return str(response)


def _event_text(event: AstrMessageEvent) -> str:
    return str(getattr(event, "message_str", "")).strip()


def _strip_command(text: str, command: str) -> str:
    stripped = text.strip()
    for prefix in (f"/{command}", command):
        if stripped.startswith(prefix):
            return stripped[len(prefix):].strip()
    return stripped


def _sender_name(event: AstrMessageEvent) -> str:
    if hasattr(event, "get_sender_name"):
        return str(event.get_sender_name())
    return "unknown"


def _stop(event: AstrMessageEvent) -> None:
    if hasattr(event, "stop_event"):
        event.stop_event()


@register(
    "astrbot_plugin_project_assistant",
    "Mai",
    "香草的资料整理命令：总结、任务拆分、风险提取和记录问答。",
    "0.1.1",
    "",
)
class ProjectAssistantPlugin(Star):
    """Explicit /项目 commands for structured note and task handling."""

    def __init__(self, context: Context, config: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(context)
        self.config = normalize_config(config)
        self.memory_path = Path(self.config.get("memory_file") or DEFAULT_MEMORY_PATH)
        self.bottle_path = Path(self.config.get("bottle_file") or DEFAULT_BOTTLE_PATH)

    @filter.command("项目帮助")
    async def project_help(self, event: AstrMessageEvent):
        _stop(event)
        yield event.plain_result(HELP_TEXT)

    @filter.command("项目记录")
    async def project_record(self, event: AstrMessageEvent):
        _stop(event)
        content = _strip_command(_event_text(event), "项目记录")
        if not content:
            yield event.plain_result(command_missing_text("/项目记录"))
            return
        append_memory(content, self.memory_path, _sender_name(event))
        yield event.plain_result("记好啦，已经放进记录里了。")

    @filter.command("项目总结")
    async def project_summary(self, event: AstrMessageEvent):
        _stop(event)
        content = _strip_command(_event_text(event), "项目总结")
        if not content:
            yield event.plain_result(command_missing_text("/项目总结"))
            return
        prompt = build_prompt("聊天总结", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

    @filter.command("项目任务")
    async def project_tasks(self, event: AstrMessageEvent):
        _stop(event)
        content = _strip_command(_event_text(event), "项目任务")
        if not content:
            yield event.plain_result(command_missing_text("/项目任务"))
            return
        prompt = build_prompt("任务拆分", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

    @filter.command("项目风险")
    async def project_risks(self, event: AstrMessageEvent):
        _stop(event)
        content = _strip_command(_event_text(event), "项目风险")
        if not content:
            yield event.plain_result(command_missing_text("/项目风险"))
            return
        prompt = build_prompt("风险提取", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

    @filter.command("项目问")
    async def project_question(self, event: AstrMessageEvent):
        _stop(event)
        content = _strip_command(_event_text(event), "项目问")
        if not content:
            yield event.plain_result(command_missing_text("/项目问"))
            return
        prompt = build_prompt("资料问答", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

    @filter.command("漂流瓶扔")
    async def drift_bottle_throw(self, event: AstrMessageEvent):
        if not self.config.get("enable_drift_bottle", True):
            yield event.plain_result(feature_disabled_text("漂流瓶"))
            return
        content = _strip_command(_event_text(event), "/漂流瓶扔")
        if not content:
            yield event.plain_result(command_missing_text("/漂流瓶扔"))
            return
        throw_bottle(content, self.bottle_path, _sender_name(event))
        yield event.plain_result("漂流瓶已投入海里。")

    @filter.command("漂流瓶捡")
    async def drift_bottle_pick(self, event: AstrMessageEvent):
        if not self.config.get("enable_drift_bottle", True):
            yield event.plain_result(feature_disabled_text("漂流瓶"))
            return
        item = pick_bottle(self.bottle_path)
        if item is None:
            yield event.plain_result("现在还没有漂流瓶，先扔一个吧。")
            return
        yield event.plain_result(f"你捡到了一个漂流瓶：\n{item.get('content', '')}")

    @filter.command("漂流瓶统计")
    async def drift_bottle_stats(self, event: AstrMessageEvent):
        if not self.config.get("enable_drift_bottle", True):
            yield event.plain_result(feature_disabled_text("漂流瓶"))
            return
        stats = bottle_stats(self.bottle_path)
        yield event.plain_result(
            f"漂流瓶统计：当前 {stats['total']} 个，累计被捡起 {stats['picked_total']} 次。"
        )

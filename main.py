import json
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

    class _Filter:
        @staticmethod
        def command(*_args: Any, **_kwargs: Any):
            def decorator(func: Any) -> Any:
                return func

            return decorator

    filter = _Filter()  # type: ignore[assignment]

    def register(*_args: Any, **_kwargs: Any):
        def decorator(cls: Any) -> Any:
            return cls

        return decorator


PLUGIN_DIR = Path(__file__).resolve().parent
DEFAULT_MEMORY_PATH = PLUGIN_DIR / "data" / "project_memory.json"
HELP_TEXT = """项目助手可用命令：
/项目帮助 - 查看命令列表
/项目总结 <聊天记录或背景> - 总结结论、待办、负责人和风险
/项目任务 <需求或目标> - 拆分成可执行任务
/项目风险 <计划或需求> - 提取风险与阻塞
/项目问 <问题> - 基于项目记忆和资料回答
/项目记录 <内容> - 记录一条重要项供后续问答使用"""


DEFAULT_CONFIG: Dict[str, Any] = {
    "default_language": "简体中文",
    "enable_group_summary": True,
    "max_context_messages": 30,
    "project_docs_path": "",
    "memory_file": str(DEFAULT_MEMORY_PATH),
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
    memory_path.write_text(
        json.dumps(list(items), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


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


def format_memory_context(items: List[Dict[str, Any]], limit: int = 10) -> str:
    if not items:
        return "暂无项目记忆。"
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
    return f"""你是运行在 QQ 群中的项目助手。请使用{language}回答。

任务类型：{task_type}

项目记忆：
{memory_context}

用户输入：
{user_input.strip()}

输出要求：
- 只输出和任务相关的内容。
- 不编造负责人、日期、外部事实；缺失信息写“待确认”。
- 需要行动项时使用清单格式。
- 如果资料不足，明确说明缺少什么。"""


def command_missing_text(command: str) -> str:
    return f"请在 {command} 后补充内容。"


async def call_llm(context: Any, prompt: str) -> str:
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
    return text.replace(command, "", 1).strip()


def _sender_name(event: AstrMessageEvent) -> str:
    if hasattr(event, "get_sender_name"):
        return str(event.get_sender_name())
    return "unknown"


@register(
    "astrbot_plugin_project_assistant",
    "Mai",
    "QQ 群项目助手：需求整理、任务拆分、聊天总结、风险提取和项目资料问答。",
    "0.1.0",
)
class ProjectAssistantPlugin(Star):
    def __init__(self, context: Context, config: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(context)
        self.config = normalize_config(config)
        self.memory_path = Path(self.config.get("memory_file") or DEFAULT_MEMORY_PATH)

    @filter.command("项目帮助")
    async def project_help(self, event: AstrMessageEvent):
        yield event.plain_result(HELP_TEXT)

    @filter.command("项目记录")
    async def project_record(self, event: AstrMessageEvent):
        content = _strip_command(_event_text(event), "/项目记录")
        if not content:
            yield event.plain_result(command_missing_text("/项目记录"))
            return
        append_memory(content, self.memory_path, _sender_name(event))
        yield event.plain_result("已记录到项目记忆。")

    @filter.command("项目总结")
    async def project_summary(self, event: AstrMessageEvent):
        content = _strip_command(_event_text(event), "/项目总结")
        if not content:
            yield event.plain_result(command_missing_text("/项目总结"))
            return
        prompt = build_prompt("聊天总结", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

    @filter.command("项目任务")
    async def project_tasks(self, event: AstrMessageEvent):
        content = _strip_command(_event_text(event), "/项目任务")
        if not content:
            yield event.plain_result(command_missing_text("/项目任务"))
            return
        prompt = build_prompt("任务拆分", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

    @filter.command("项目风险")
    async def project_risks(self, event: AstrMessageEvent):
        content = _strip_command(_event_text(event), "/项目风险")
        if not content:
            yield event.plain_result(command_missing_text("/项目风险"))
            return
        prompt = build_prompt("风险提取", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

    @filter.command("项目问")
    async def project_question(self, event: AstrMessageEvent):
        content = _strip_command(_event_text(event), "/项目问")
        if not content:
            yield event.plain_result(command_missing_text("/项目问"))
            return
        prompt = build_prompt("项目问答", content, self.config, load_memory(self.memory_path))
        yield event.plain_result(await call_llm(self.context, prompt))

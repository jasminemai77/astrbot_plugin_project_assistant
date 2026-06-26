# AstrBot Project Assistant

一个基于 AstrBot 的 QQ 项目助手插件，适合在 QQ 群中整理需求、拆分任务、总结讨论、提取风险和记录项目资料。

## Features

- `/项目帮助`：查看命令列表。
- `/项目总结 <聊天记录或背景>`：总结结论、待办、负责人和风险。
- `/项目任务 <需求或目标>`：拆分成可执行任务。
- `/项目风险 <计划或需求>`：提取风险与阻塞。
- `/项目问 <问题>`：基于项目记忆回答项目问题。
- `/项目记录 <内容>`：记录一条重要项目记忆。
- `/漂流瓶扔 <内容>`：投放一个匿名漂流瓶。
- `/漂流瓶捡`：随机捡起一个漂流瓶。
- `/漂流瓶统计`：查看漂流瓶数量和被捡起次数。

## Install

在 AstrBot 根目录下执行：

```bash
git clone <repo-url> data/plugins/astrbot_plugin_project_assistant
```

然后在 AstrBot 管理面板启用插件，按需配置 QQ 官方机器人平台和当前使用的 LLM 服务。

## Run With AstrBot

本插件不能单独启动，它需要由 AstrBot 加载运行。

源码方式启动 AstrBot：

```bash
git clone https://github.com/AstrBotDevs/AstrBot.git
cd AstrBot
uv sync
uv run main.py
```

Docker 方式启动 AstrBot：

```bash
mkdir astrbot
cd astrbot
docker run -itd -p 6185:6185 -p 6199:6199 -v $PWD/data:/AstrBot/data --name astrbot soulter/astrbot:latest
```

启动后访问管理面板：

```text
http://localhost:6185
```

将插件克隆到 AstrBot 的 `data/plugins/` 后，重启 AstrBot 或在管理面板中刷新插件列表。

## Publish To GitHub

先在 GitHub 新建一个空仓库，不要勾选 README、.gitignore 或 License。然后在本插件目录执行：

```bash
git remote add origin https://github.com/<your-name>/astrbot_plugin_project_assistant.git
git push -u origin main
git push origin v0.1.0
```

如果远程仓库已经存在内容，先确认是否需要保留远程文件，再决定是否合并或清空远程仓库。

## Local Development

```bash
python -m pytest
python -m py_compile main.py
```

插件运行数据默认写入 `data/project_memory.json`，该目录已被 `.gitignore` 排除。

## Configuration

配置项见 `_conf_schema.json`：

- `default_language`：默认回复语言。
- `enable_group_summary`：是否启用群聊总结能力。
- `max_context_messages`：构造上下文时最多参考的消息数量。
- `project_docs_path`：项目资料目录或文件路径。
- `memory_file`：项目记忆 JSON 文件路径。
- `enable_drift_bottle`：是否启用漂流瓶功能。
- `bottle_file`：漂流瓶 JSON 文件路径。

## Security

不要提交 QQ 官方机器人密钥、App Secret、LLM API Key、`.env`、运行日志或真实用户聊天数据。

## License

MIT

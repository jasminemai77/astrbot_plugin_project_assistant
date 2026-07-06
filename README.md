# AstrBot Full Runtime

这是一个本地 AstrBot QQ 机器人运行项目快照，包含：

- `AstrBotCore/`：AstrBot 主程序代码、启动脚本和当前本地新增脚本。
- `AstrBotCore/data/plugins/`：当前本地安装的插件源码。
- `AstrBot/`：额外的本地插件项目与示例资料。

本仓库不提交真实运行数据、聊天记录、日志、数据库、Dashboard 密码、LLM API Key、NapCat Token、Tavily Key、Gemini Key 等敏感信息。

## 本地启动

进入主程序目录：

```powershell
cd .\AstrBotCore
.\start_astrbot.ps1
```

如果 PowerShell 禁止执行脚本，可以先运行：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

也可以使用：

```powershell
cd .\AstrBotCore
python main.py
```

## 配置说明

首次运行后，AstrBot 会重新生成 `AstrBotCore/data/` 下的运行配置。你需要在 WebUI 或本地配置里重新填：

- LLM Provider，例如 Gemini / OpenAI compatible / 硅基流动等。
- OneBot / NapCat WebSocket 地址。
- 搜索功能的 Tavily API Key 或其他搜索 Provider。
- Dashboard 用户名和密码。
- 各插件自己的配置项。

## 插件目录

当前插件源码放在：

```text
AstrBotCore/data/plugins/
```

如果 AstrBot 运行时没有自动识别插件，确认插件目录仍是：

```text
AstrBotCore/data/plugins/<plugin_name>/
```

然后重启 AstrBot。

## 注意

这个仓库是“可恢复运行环境”的代码快照，不是把本地运行状态完整公开。真实用户数据、聊天历史、数据库和密钥应该只保存在本机或服务器本地。

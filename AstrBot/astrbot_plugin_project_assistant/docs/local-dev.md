# 本地开发

## 推荐流程

1. 将仓库克隆到 AstrBot 的 `data/plugins/` 目录。
2. 在 AstrBot 管理面板启用插件。
3. 修改代码后重启 AstrBot 或重载插件。
4. 使用测试群发送 `/项目帮助`、`/项目任务`、`/项目记录` 验证。

## 无 AstrBot 环境的基础检查

```bash
python -m py_compile main.py
python -m pytest
```

测试只覆盖插件的纯 Python 辅助逻辑，不替代真实 QQ 平台联调。

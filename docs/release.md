# 发布流程

## 版本

从 `v0.1.0` 开始使用语义化版本：

- 修复问题：递增 patch，例如 `v0.1.1`。
- 新增兼容能力：递增 minor，例如 `v0.2.0`。
- 不兼容变更：递增 major，例如 `v1.0.0`。

## 发布前检查

```bash
python -m py_compile main.py
python -m pytest
git status --short
```

确认没有提交以下内容：

- `.env`
- QQ Token 或 Secret
- LLM API Key
- 真实聊天记录
- `data/` 运行数据
- 日志文件

## GitHub Release

1. 更新 `metadata.yaml` 和 README 中的版本说明。
2. 创建 tag，例如 `v0.1.0`。
3. 在 GitHub Release 中填写主要变更、安装方式和兼容说明。

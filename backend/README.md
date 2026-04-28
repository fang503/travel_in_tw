# Backend

## 启动

```bash
python -m pip install -e .[dev]
uvicorn app.main:app --reload --port 8000
```

默认数据库为 `backend/travel_orders.db`，可通过 `.env` 覆盖为 PostgreSQL。

当前支持的订单来源平台为 `KKday`、`Klook` 与 `Rezio`。

## AI 预处理

默认关闭。

如需启用基于 OpenAI `gpt-5.4` 的订单文件 AI 预处理，在 `.env` 中配置：

```bash
AI_PREPROCESS_ENABLED=true
AI_PREPROCESS_PROVIDER=openai
AI_PREPROCESS_MODEL=gpt-5.4
AI_PREPROCESS_API_KEY=your_openai_api_key
AI_PREPROCESS_BASE_URL=
```

AI 预处理使用的 skill 提示文件位于 `backend/app/skills/import_preprocess_openai_skill.md`。

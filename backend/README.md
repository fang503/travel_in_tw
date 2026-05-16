# Backend

## 日志与观测性

服务启动时会初始化统一日志配置，默认写入 `./logs/app.log` 和 `./logs/error.log`，同时输出到控制台。生产环境建议在 `.env` 中使用以下配置，便于日志采集器按 JSON 解析：

```bash
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_DIR=./logs
LOG_ROTATE_MB=20
LOG_BACKUP_COUNT=10
ACCESS_LOG_ENABLED=true
```

每个 HTTP 请求都会返回 `X-Request-ID`，运行日志中的 `request_id` 与响应头保持一致。用户反馈错误时，可先用该 ID 查询 `request.failed`、`unhandled_exception` 和对应业务事件。后台定时任务日志会包含 `job_run_id`，用于串联一次 scheduler tick 内的账号同步、邮件同步或提醒生成。

服务提供 `/metrics` 端点，输出 Prometheus 文本格式指标，包括 HTTP 请求总量、请求耗时直方图和 scheduler job 成功/失败计数。生产部署时应由 Prometheus 或兼容采集器抓取该端点，并基于 5xx 错误率、请求耗时和 scheduler 失败计数配置告警。

## 启动

```bash
python -m pip install -e .[dev]
uvicorn app.main:app --reload --port 8000
```

默认数据库为 `backend/travel_orders.db`，可通过 `.env` 覆盖为 PostgreSQL。

当前支持的订单来源平台为 `KKday`、`Klook` 与 `Rezio`。

## AI 预处理

默认关闭。

如需启用基于 OpenAI `gpt-4o` 的订单文件 AI 预处理，在 `.env` 中配置：

```bash
AI_PREPROCESS_ENABLED=true
AI_PREPROCESS_PROVIDER=openai
AI_PREPROCESS_MODEL=gpt-4o
AI_PREPROCESS_API_KEY=your_openai_api_key
AI_PREPROCESS_BASE_URL=
```

AI 预处理使用的 skill 提示文件位于 `backend/app/skills/import_preprocess_openai_skill.md`。

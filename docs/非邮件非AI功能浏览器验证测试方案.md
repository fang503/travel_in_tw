# 非邮件、非 AI 功能浏览器验证测试方案

- 文档日期：2026-05-09
- 执行者：Codex
- 适用范围：台湾旅游订单运营自动化系统
- 排除范围：邮件管理相关页面与接口、AI 导入预处理配置与模型选项接口、AI 客服或 AI 对话类能力
- 验证方式：本地浏览器自动化控制前端页面，通过同源页面调用后端接口，验证接口状态码、响应结构、业务结果与权限边界

## 1. 测试目标

本方案用于验证除邮件管理和 AI 功能外，系统当前已交付功能接口是否符合预期，重点覆盖：

1. 登录、当前用户、退出、改密、多会话列表与单会话撤销。
2. 平台账号新增、读取、编辑、删除。
3. KKday、Klook、Rezio 订单文件导入、单文件同步、重复/更新识别。
4. 订单列表、关键词筛选、平台筛选、CSV 导出、订单时间线。
5. 导入批次、导入文件、任务运行记录、异常池处理。
6. 仪表盘、订单统计、履约结构化字段展示所依赖的接口。
7. 用户管理与 admin/operator/vendor 权限边界。
8. 前端关键页面登录态加载：Dashboard、Import/Export、Fulfillment Center、Order Stats、Settings。

## 2. 范围边界

纳入验证的接口：

| 模块 | 接口 |
| --- | --- |
| 健康检查 | `GET /health` |
| 认证与会话 | `POST /api/auth/login`、`GET /api/auth/me`、`POST /api/auth/logout`、`GET /api/auth/sessions`、`DELETE /api/auth/sessions/{id}`、`POST /api/auth/change-password` |
| 仪表盘 | `GET /api/dashboard` |
| 平台账号 | `GET/POST /api/platform-accounts`、`PUT/DELETE /api/platform-accounts/{id}` |
| 订单 | `GET /api/orders`、`GET /api/orders/export`、`GET /api/orders/{id}/timeline` |
| 统计 | `GET /api/order-stats/overview` |
| 导入 | `GET /api/import-batches`、`GET/PATCH /api/import-exceptions`、`GET /api/platform-accounts/{id}/import-files`、`POST /api/platform-accounts/{id}/upload-order-file`、`GET /api/task-runs`、`POST /api/sync-jobs/run`、`POST /api/sync-jobs/run-file` |
| 用户 | `GET/POST /api/users`、`PUT /api/users/{id}` |

明确排除：

1. 所有 `/api/email-*` 接口。
2. `/api/ai-preprocess-settings`。
3. `/api/ai-model-options`。
4. 邮件管理页面 `frontend/public/stitch/email-management.html`。
5. 任何外部邮箱、SMTP、IMAP、AI 模型供应商调用。

## 3. 测试环境

| 项目 | 配置 |
| --- | --- |
| 执行位置 | `E:\project\travel_in_tw` |
| 后端 | FastAPI 本地临时端口 |
| 前端 | 临时静态副本 + Python `http.server` 本地临时端口 |
| 数据库 | `.codex/browser_non_email_ai_validation_*/db/travel_orders_browser_validation.db` 隔离 SQLite |
| 浏览器 | Playwright Chromium headless |
| 测试数据 | `sample_data/kkday_orders.xlsx`、`klook_orders.xlsx`、`rezio_orders.xlsx`、`kkday_invalid.xlsx`、`klook_invalid.xlsx`、`rezio_invalid.xlsx`、`kkday_orders_update.xlsx` |

执行脚本：

```powershell
cd E:\project\travel_in_tw
python .codex\browser_non_email_ai_validation.py
```

补充后端回归命令：

```powershell
cd E:\project\travel_in_tw\backend
python -m pytest tests\test_sync_flow.py -k "not email and not ai and not preprocess and not provider"
```

## 4. 浏览器验证清单

| 编号 | 模块 | 操作 | 预期结果 |
| --- | --- | --- | --- |
| AUTH-01 | 登录 | 打开登录页，输入 `admin/admin123456` 并提交 | 跳转 Dashboard，localStorage 写入 Token |
| AUTH-02 | 当前用户 | 带 Token 请求 `/api/auth/me` | 返回 admin、角色、权限列表 |
| AUTH-03 | 多会话 | 同一用户登录两次后读取 `/api/auth/sessions` | 返回当前会话与其他会话 |
| AUTH-04 | 会话撤销 | 删除非当前会话 | 被删除 Token 访问 `/api/auth/me` 返回 401 |
| AUTH-05 | 修改密码 | 修改测试用户密码 | 旧密码登录失败，新密码登录成功 |
| ACC-01~03 | 平台账号 | 分别创建 KKday/Klook/Rezio 账号 | 返回账号 id、平台、导入目录 |
| ACC-04 | 平台账号 | 读取账号列表 | 返回本轮创建账号 |
| ACC-05 | 平台账号 | 编辑临时账号 | 名称、平台、频率、启用状态更新 |
| ACC-06 | 平台账号 | 删除临时账号 | 返回删除成功 |
| SYNC-KKday/Klook/Rezio | 导入同步 | 按平台账号触发目录同步 | `status=completed`，新增订单数大于 0 |
| EXC-KKday/Klook/Rezio | 异常池 | 导入异常样例 | `exception_count > 0` |
| SYNC-UPDATE-01 | 更新识别 | 放入 KKday 更新文件再同步 | `updated_orders > 0` 且不重复新增 |
| ORDER-01 | 订单列表 | 读取 `/api/orders?limit=2000` | 包含三大平台订单 |
| ORDER-02 | 订单筛选 | 按关键词和平台筛选 | 结果命中目标订单，平台一致 |
| ORDER-03 | 履约字段 | 检查 Klook/Rezio 结构化字段 | 至少存在旅客、航班或履约结构 |
| ORDER-04 | CSV 导出 | 按 KKday 导出 | 返回 `text/csv` 且包含目标订单号 |
| ORDER-05 | 时间线 | 请求订单时间线 | 返回目标订单且 `items` 非空 |
| DASH-01 | 仪表盘 | 请求 `/api/dashboard` | `order_count` 与导入结果一致 |
| STAT-01 | 统计 | 请求 `/api/order-stats/overview` | 返回 KPI、趋势、变更记录结构 |
| STAT-02 | 统计筛选 | `change_type=updated` | 成功返回更新类变更记录结构 |
| IMPORT-01 | 批次 | 读取 `/api/import-batches` | 返回同步批次 |
| IMPORT-02 | 任务 | 读取 `/api/task-runs` | 返回同步任务 |
| IMPORT-03 | 文件 | 读取账号导入文件 | 返回已处理文件 |
| IMPORT-04 | 上传 | 浏览器 FormData 上传订单文件 | 返回文件名、指纹、未处理状态 |
| IMPORT-05 | 单文件同步 | 对上传文件执行 `run-file` | `files_scanned=1` 且完成 |
| EXC-04~06 | 异常处理 | 读取、标记解决、重新打开异常 | 状态与处理人字段符合预期 |
| USER-01~04 | 用户管理 | 列表、新增、编辑用户 | admin 可管理，字段生效 |
| PERM-01~08 | 权限 | operator/vendor 正负权限验证 | 允许项 200，禁止项 403，vendor 数据隔离 |
| PAGE-* | 前端页面 | 打开核心页面 | 页面 ready，未重定向到登录 |
| SCOPE-01 | 范围控制 | 汇总浏览器捕获 API | 不出现邮件或 AI 接口调用 |

## 5. 通过标准

1. 所有纳入范围的浏览器验证检查项通过率为 100%。
2. 捕获 API 调用中不得包含 `/api/email-*`、`/api/ai-preprocess-settings`、`/api/ai-model-options`。
3. 正向接口返回预期 200 状态与业务字段。
4. 权限负向用例返回预期 401 或 403，并且不会造成后续流程中断。
5. 导入、异常、统计、订单时间线和导出功能能在隔离数据库中形成闭环。

## 6. 本轮执行结果

本轮最终执行结果见：

- JSON 报告：`E:\project\travel_in_tw\.codex\browser_non_email_ai_validation_20260509_214213\report.json`
- Markdown 报告：`E:\project\travel_in_tw\.codex\browser_non_email_ai_validation_20260509_214213\report.md`
- 自动化脚本：`E:\project\travel_in_tw\.codex\browser_non_email_ai_validation.py`

结果摘要：

| 项目 | 结果 |
| --- | --- |
| 浏览器检查项 | 54/54 通过 |
| 捕获 API 调用 | 103 次 |
| 页面错误 | 0 |
| 邮件/AI 接口调用 | 0 |
| 负向权限接口 | 401/403 均符合预期 |
| 后端补充回归 | 27 passed, 11 deselected |

说明：浏览器 console 中记录的 401/403 为权限负向用例刻意触发，已在 PERM/AUTH 检查项中作为预期结果断言通过；`net::ERR_FAILED` 来自脚本主动阻断外部字体请求，避免本地验证依赖外网字体加载。

## 7. 真实 UI E2E 点击验证补充结果

用户进一步明确要求执行真正的 UI E2E 测试，模拟用户点击测试。本节记录 2026-05-09 追加执行结果。

执行脚本：

```powershell
cd E:\project\travel_in_tw
python .codex\browser_non_email_ai_ui_e2e.py
```

本轮最终执行结果见：

- JSON 报告：`E:\project\travel_in_tw\.codex\browser_non_email_ai_ui_e2e_20260509_222227\report.json`
- Markdown 报告：`E:\project\travel_in_tw\.codex\browser_non_email_ai_ui_e2e_20260509_222227\report.md`
- 自动化脚本：`E:\project\travel_in_tw\.codex\browser_non_email_ai_ui_e2e.py`

结果摘要：

| 项目 | 结果 |
| --- | --- |
| UI E2E 点击检查项 | 17/17 通过 |
| 浏览器捕获后端 API | 295 次 |
| 测试准备/核验 API | 3 次 |
| Console error | 0 |
| Page error | 0 |
| 邮件/AI 接口调用 | 0 |
| 下载产物 | 2 个 |
| 后端补充回归 | 27 passed, 11 deselected |

真实 UI 操作覆盖：

- 登录页输入账号密码并提交。
- 侧边栏跳转 Settings、Import/Export、Dashboard、Fulfillment Center、Order Stats。
- Settings 页面点击创建、编辑、删除平台账号；点击创建和编辑用户。
- Import/Export 页面选择上传账号、点击上传区域、通过文件选择器上传样例文件、点击处理按钮、点击异常状态按钮。
- Dashboard 页面输入搜索、选择平台筛选、点击订单行打开详情、点击导出 CSV。
- Fulfillment Center 页面点击刷新、输入关键词筛选、查看详情、切换模式、点击重置。
- Order Stats 页面输入日期、选择变更类型、点击重置、点击导出 CSV。
- 使用 operator/vendor 身份验证页面元素可见性、导航权限和直接访问拦截。
- 使用两个浏览器上下文验证同一用户多会话撤销。
- 点击修改密码按钮，通过浏览器 prompt 输入旧密码、新密码和确认密码，并验证旧密码失败、新密码可登录。

说明：本节是真实页面交互 E2E；第 6 节为浏览器环境中的接口级验证。两者都明确排除了邮件管理和 AI 功能。为避免 Settings 页面自动触达 AI 配置接口，本轮 UI E2E 仅在临时前端副本中关闭 AI 设置面板，项目源码未修改。

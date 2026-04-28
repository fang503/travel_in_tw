# 台湾旅游订单自动化桌面系统 MVP 方案

## Summary
为台湾旅游公司规划一套“中央服务端 + 桌面工作台”的订单自动化系统。MVP 聚焦 `KKday/Klook 导出文件目录自动采集 -> 订单解析标准化 -> 新增/更新落库 -> 异常入池 -> 定时多次执行` 这一条主链路，不把欢迎邮件、AI 分析、智能客服放入第一阶段。当前仓库看起来尚未有现成骨架，按从零搭建规划。

## Key Changes
- 架构定为三层：
  - 桌面端：`Tauri + React + TypeScript`，只承担运营工作台能力，不承担核心同步逻辑。
  - 服务端：`FastAPI` 提供订单、任务、异常、平台配置 API，并承载调度入口。
  - 数据层：`PostgreSQL` 存订单主数据，`Redis` 作为任务/缓存支撑；MVP 调度优先 `APScheduler`，暂不引入 Celery。
- MVP 输入源固定为“平台导出的 Excel/CSV 文件目录”：
  - 每个平台、每个账号配置一个监控目录。
  - 每次调度扫描新文件，生成 `import_batch`。
  - 文件级去重基于文件指纹；订单级去重基于 `source_platform + platform_account_id + platform_order_id`。
- 解析与标准化按“平台独立 parser + 统一订单 DTO”设计：
  - 每个平台单独实现解析器，避免不同模板耦合。
  - 统一订单字段至少包含：平台、平台账号、平台订单号、客户姓名、电话、邮箱、产品名、出行日期、人数、金额、币种、订单状态、下单时间、备注、原始载荷。
  - parser 输出三类结果：有效订单、可修复异常、不可识别异常。
- 落库与变更识别：
  - 新订单直接插入。
  - 已存在订单做字段差异比较，有变化则更新并写 `order_change_logs`。
  - 取消、改期、金额变更、联系人变更都按“状态/字段变更”记录，不做静默覆盖。
- 异常处理最小闭环：
  - 首版异常类型：缺少订单号、关键联系人缺失、日期格式异常、产品映射失败、重复冲突。
  - MVP 先支持“自动标记 + 列表查看 + 手动重试”，手工修正台可作为第二阶段补充。
- 桌面端页面只保留 MVP 必要能力：
  - 登录页
  - 仪表盘
  - 订单列表/详情
  - 导入批次列表
  - 异常列表
  - 任务执行记录
  - 平台目录配置页
- 建议的核心接口/类型：
  - `POST /api/platform-accounts`
  - `POST /api/sync-jobs/run`
  - `GET /api/task-runs`
  - `GET /api/import-batches`
  - `GET /api/orders`
  - `GET /api/import-exceptions`
  - 核心类型：`PlatformAccount`、`ImportBatch`、`NormalizedOrder`、`Order`、`OrderChangeLog`、`ImportException`、`TaskRun`
- 数据库最小表集合：
  - `platform_accounts`
  - `import_batches`
  - `orders`
  - `order_change_logs`
  - `import_exceptions`
  - `task_runs`
  - `users`
  - `audit_logs`
- 实施顺序：
  1. 服务端基础骨架、数据库 schema、认证与配置模型
  2. KKday/Klook 文件解析器和统一订单标准化
  3. 批次导入、幂等去重、订单 upsert、变更日志
  4. APScheduler 定时任务与任务执行记录
  5. 桌面端工作台页面与接口联调
  6. Docker Compose 本地部署与演示数据流

## Public APIs / Interfaces / Types
- 服务端暴露 REST API 给桌面端，桌面端不直接访问数据库或文件目录。
- 统一订单接口契约：
  - 输入：平台文件路径、平台账号配置、解析模板版本
  - 输出：`NormalizedOrder[]` 与 `ImportException[]`
- 调度接口契约：
  - 输入：平台账号 ID、触发方式（manual/scheduled）
  - 输出：`task_run_id`、批次统计、成功/失败数量
- 订单幂等规则：
  - 唯一键默认采用 `source_platform + platform_account_id + platform_order_id`
  - 如果后续某平台没有稳定订单号，再补充二级匹配规则，不在 MVP 预设复杂合并逻辑

## Test Plan
- 解析器测试：
  - KKday 样例 Excel/CSV 可正确提取标准字段
  - Klook 样例 Excel/CSV 可正确提取标准字段
  - 缺列、空值、日期异常、乱码场景进入异常池
- 同步测试：
  - 首次导入生成新订单
  - 同一文件重复扫描不重复入库
  - 同一订单字段变更时更新主表并新增变更日志
  - 取消/改期状态能被正确识别为更新
- 调度测试：
  - 定时任务可按日多次运行
  - 单次失败会记录任务状态和错误信息
  - 手动触发与定时触发都能生成独立批次与日志
- 桌面端验收：
  - 能查看最新同步结果、异常数量、订单详情
  - 能手动触发一次同步
  - 能查看批次处理统计与失败原因

## Assumptions
- 订单源文件由运营或平台自动导出到本地/共享目录，MVP 不接 API、不接邮箱附件。
- 系统为多用户协作场景，采用中央 PostgreSQL 和中央 FastAPI 服务端。
- MVP 暂不实现欢迎邮件、AI 分析、智能客服、PDF/OCR。
- MVP 默认仅支持 `KKday` 与 `Klook`，后续平台通过新增 parser 扩展。
- 鉴权、审计、权限保留基础能力，但不在第一阶段展开复杂角色流转。

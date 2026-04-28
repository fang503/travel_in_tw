# 系统验收测试 SOP

- 文档日期：2026-04-26
- 执行者身份：Codex
- 适用范围：台湾旅游订单自动化系统第一期与第一期增强能力验收
- 覆盖模块：订单导入、订单筛选导出、异常池、订单变更记录、邮件收件箱、邮件事件、订单自动回写、发件提醒、订单时间线、履约视图、统计页、权限基础流程

## 1. 测试目标

本 SOP 用于指导测试人员按固定流程验证系统是否满足以下业务闭环：

1. 能生成并准备 KKday、Klook、Rezio 订单测试数据。
2. 能导入订单文件，自动识别字段、入库、记录新增与变更。
3. 能处理异常订单并进入异常池。
4. 能同步平台通知邮件，解析订单号与常见改单内容，匹配订单并自动回写。
5. 能生成并发送客户提醒邮件。
6. 能验证订单中心、导入导出、订单统计、邮件管理、履约中心、订单详情时间线等核心功能。

## 2. 环境准备

### 2.1 启动后端

```powershell
cd E:\project\travel_in_tw\backend
python -m pip install -e .[dev]
python -m uvicorn app.main:app --reload --port 8000
```

验证后端健康状态：

```powershell
Invoke-RestMethod http://localhost:8000/health
```

预期结果：

```json
{"status":"ok"}
```

### 2.2 启动前端

```powershell
cd E:\project\travel_in_tw\frontend
npm install
npm run dev
```

浏览器打开：

```text
http://localhost:5173/stitch/login.html
```

默认登录账号：

```text
用户名：admin
密码：admin123456
```

### 2.3 邮件功能配置

邮件管理需要在 `backend/.env` 中配置以下项：

```env
EMAIL_ENCRYPTION_KEY=请填写一段稳定的本地测试密钥
EMAIL_SYNC_POLL_MINUTES=5
EMAIL_DEFAULT_SYNC_INTERVAL_MINUTES=30
EMAIL_AUTO_APPLY_CONFIDENCE_THRESHOLD=0.85
EMAIL_REMINDER_DAYS_BEFORE=3
EMAIL_REMINDER_ENABLED=false
```

说明：

- `EMAIL_ENCRYPTION_KEY` 未配置时，邮箱账号密码无法保存，邮件定时同步不会启动。
- 测试真实收发邮件时，建议使用专门的测试邮箱，不使用真实客户邮箱。
- Gmail 需使用 App Password，不要使用登录密码。

## 3. 生成测试数据

### 3.1 推荐测试目录

建议每轮测试创建独立目录，避免旧批次、文件指纹和历史数据影响判断：

```powershell
$TestRoot = "E:\project\travel_in_tw\sample_data\sop_run_20260426"
New-Item -ItemType Directory -Force $TestRoot
```

### 3.2 准备正常订单数据

从项目样例复制正常订单文件：

```powershell
Copy-Item E:\project\travel_in_tw\sample_data\kkday_orders.xlsx $TestRoot\
Copy-Item E:\project\travel_in_tw\sample_data\klook_orders.xlsx $TestRoot\
Copy-Item E:\project\travel_in_tw\sample_data\rezio_orders.xlsx $TestRoot\
```

测试目的：

- `kkday_orders.xlsx`：验证 KKday 标准订单解析。
- `klook_orders.xlsx`：验证 Klook 标准订单解析。
- `rezio_orders.xlsx`：验证 Rezio 多工作表解析、旅客与航班字段结构化。

### 3.3 准备异常订单数据

复制异常样例：

```powershell
Copy-Item E:\project\travel_in_tw\sample_data\kkday_invalid.xlsx $TestRoot\
Copy-Item E:\project\travel_in_tw\sample_data\klook_invalid.xlsx $TestRoot\
Copy-Item E:\project\travel_in_tw\sample_data\rezio_invalid.xlsx $TestRoot\
```

预期异常类型：

- 缺少订单号。
- 缺少联系人或产品名。
- 日期格式异常。
- Rezio 旅客/销售表缺少关键订单编号。

### 3.4 准备订单变更数据

复制更新样例：

```powershell
Copy-Item E:\project\travel_in_tw\sample_data\kkday_orders_update.xlsx $TestRoot\
```

测试目的：

- 验证同一平台账号、同一平台订单号再次导入时不会重复创建订单。
- 验证订单状态、日期、金额、备注等字段变化会写入订单变更记录。
- 验证订单统计页可显示最近变更。

### 3.5 生成邮件测试内容

准备三类邮件正文，用于发送到测试业务邮箱。

取消通知：

```text
主题：KKday 訂單取消通知 訂單編號：26KKTEST001

訂單編號：26KKTEST001
取消通知：此訂單已由平台取消。
```

改期通知：

```text
主题：KKday 訂單改期通知 訂單編號：26KKTEST001

訂單編號：26KKTEST001
改期至：2026-05-03
人數：4
航班編號：BR123
備註：客人已確認改期
```

补充资料通知：

```text
主题：Klook Additional Info Booking ID: BXT207093

Booking ID: BXT207093
Additional Info: Guest updated LINE ID and flight details.
Flight No: JL752
Passengers: 2
Remark: Please confirm arrival pickup sign.
```

## 4. 导入测试数据

### 4.1 新增平台账号

进入前端：

```text
Settings -> Add Platform Account
```

分别新增平台账号：

| 平台 | source_platform | import_dir |
| --- | --- | --- |
| KKday 测试账号 | KKday | `E:\project\travel_in_tw\sample_data\sop_run_20260426` |
| Klook 测试账号 | Klook | `E:\project\travel_in_tw\sample_data\sop_run_20260426` |
| Rezio 测试账号 | Rezio | `E:\project\travel_in_tw\sample_data\sop_run_20260426` |

验收标准：

- 平台账号保存成功。
- 平台账号显示为启用状态。
- 导入目录路径正确。

### 4.2 导入正常订单

进入：

```text
Order Import
```

选择对应平台账号，点击文件旁的导入按钮，或点击刷新后执行单文件导入。

验收标准：

- 导入任务状态为 completed。
- Dashboard 出现新增订单。
- 订单字段包含平台、订单号、客户、产品、出行日期、人数、状态。
- Klook/Rezio 订单可在履约中心看到航班、旅客、机场或服务类型字段。

### 4.3 导入异常订单

继续导入异常样例文件。

验收标准：

- 异常文件不会导致系统崩溃。
- Order Import 页面显示异常记录。
- 异常池记录包含异常类型、行号、异常说明和原始数据。

### 4.4 导入订单变更数据

导入 `kkday_orders_update.xlsx`。

验收标准：

- 已存在订单不会重复新增。
- 同订单字段变化会计入 updated orders。
- Order Stats 页面 `Order Change Records` 中出现变更记录。
- 点开订单详情，订单时间线中出现订单更新事件。

## 5. 邮件收发与自动处理测试

### 5.1 新增测试邮箱账号

进入：

```text
Email Management -> Email Settings -> Add Account
```

填写测试邮箱：

| 字段 | 示例 |
| --- | --- |
| Email Address | `business-test@example.com` |
| Display Name | `Business Test Mailbox` |
| IMAP Host | 邮箱服务商提供的 IMAP 地址 |
| IMAP Port | 993 |
| SMTP Host | 邮箱服务商提供的 SMTP 地址 |
| SMTP Port | 587 |
| Sync Interval | 5 或 30 |
| Enable Sync | 勾选 |

点击 `Test Connection`。

验收标准：

- IMAP 测试成功。
- SMTP 测试成功。
- 邮箱账号保存成功。

### 5.2 发送测试邮件到业务邮箱

从另一个测试邮箱向业务邮箱发送第 3.5 节中的取消、改期、补充资料邮件。

注意：

- 发件人域名若不是 `kkday.com`、`mail.kkday.com`、`klook.com` 或 `mail.klook.com`，系统可能无法自动识别平台。
- 若发件人不是平台域名，可在邮件主题和正文中明确写入 `KKday`、`Klook` 与订单号，作为人工审核测试用例。

### 5.3 手动同步收件箱

进入：

```text
Email Management -> Inbox -> Sync Now
```

验收标准：

- Inbox 出现新邮件。
- 邮件状态从 pending 变为 processed。
- Email Events 出现对应事件。
- 可识别订单号的邮件被匹配到订单。

### 5.4 验证自动回写订单

对取消通知，进入订单详情检查：

- 订单状态应变为 `cancelled`。
- 订单时间线应出现邮件事件和订单变更事件。

对改期通知，检查：

- 出行日期变为邮件中的新日期。
- 人数、航班号、备注按邮件内容更新。
- 订单状态变为 `rescheduled` 或进入人工审核。
- 订单时间线包含邮件事件、字段变更和履约快照。

对补充资料通知，检查：

- 可提取字段应写入订单。
- 无法确认的邮件进入 `manual_review`。
- 人工审核按钮可执行 approve / reject。

### 5.5 生成人工待处理测试

发送一封不包含订单号的邮件：

```text
主题：Klook 修改通知

客人希望修改航班资料，但邮件未提供 Booking ID。
```

验收标准：

- 邮件事件进入人工审核状态。
- 系统不应错误回写任意订单。

### 5.6 生成并发送客户提醒邮件

进入：

```text
Email Management -> Outbox -> Generate Reminders
```

验收标准：

- 系统生成出行提醒邮件草稿或队列记录。
- Outbox 中出现提醒邮件。
- 点击 Send 后状态变为 sent，失败时显示 failed。
- 若启用 SMTP，测试邮箱实际收到提醒邮件。

补充验证：

- 点击 `Sync Sent Mail` 后，已发送邮件能回到 Outbox 列表中。
- 发送失败时保留错误状态，便于重试或删除。

## 6. 系统其他功能验证

### 6.1 Dashboard 订单中心

验证项：

- 订单列表能显示导入订单。
- 可按平台、账号、订单状态、订购日期、出行日期、关键词筛选。
- 点击订单行可打开详情。
- 详情中显示基础信息、客户信息、产品信息、原始资料、订单时间线。

验收标准：

- 筛选结果与测试数据一致。
- 时间线按时间倒序展示订单变更、邮件事件、履约快照。

### 6.2 条件导出

在 Dashboard 设置筛选条件后点击导出。

验收标准：

- 下载 CSV 文件。
- CSV 内容只包含当前筛选条件下的订单。
- CSV 包含平台订单号、客户、电话、邮箱、产品、出行日期、状态、航班、履约状态、备注等字段。

### 6.3 Order Import 导入导出页

验证项：

- 文件上传。
- 单文件导入。
- 已导入文件显示 processed。
- 异常文件显示异常原因。
- 批次进度和任务记录可刷新。

验收标准：

- 重复上传同名文件会生成带时间戳的新文件。
- 已处理文件不会被重复批次处理。
- 异常文件不会阻塞其他文件。

### 6.4 Order Stats 统计页

验证项：

- 总订单数。
- 已确认、已取消、待处理订单数。
- 订单变更数。
- 产品数。
- 订单趋势图。
- 最近订单变更记录。

验收标准：

- 导入正常订单后统计数增加。
- 导入变更文件或处理邮件改期后，变更记录增加。
- 日期筛选和变更类型筛选生效。

### 6.5 Fulfillment Center 履约中心

验证项：

- Visa 订单进入签证视图。
- Fast Track 订单进入快速通关视图。
- 可按平台、服务类型、履约状态、关键词筛选。
- 订单详情能打开并显示完整订单资料。

验收标准：

- Klook/Rezio 的旅客、航班、机场、联系方式能结构化展示。
- 订单更新后履约状态与订单状态保持一致或可追踪。

### 6.6 Email Management 邮件管理

验证项：

- Inbox 邮件列表、详情。
- Email Events 事件列表。
- Outbox 发件箱。
- Email Settings 邮箱账号。
- pending/manual_review 事件的 approve/reject。

验收标准：

- 收件、解析、匹配、回写、人工审核、发件均有可见记录。
- 不确定邮件不会被错误自动回写。

### 6.7 用户与权限基础验证

验证项：

- admin 可以管理平台账号、用户、邮箱、导入、导出。
- operator 可以处理运营工作，但不能管理管理员功能。
- vendor 只能看到分配给自己的平台账号订单。

验收标准：

- 非授权用户无法访问未授权页面或接口。
- vendor 的订单列表不出现未分配平台账号数据。

## 7. API 快速验证命令

### 7.1 登录获取 Token

```powershell
$Login = Invoke-RestMethod `
  -Uri http://localhost:8000/api/auth/login `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"username":"admin","password":"admin123456"}'

$Headers = @{ Authorization = "Bearer $($Login.token)" }
```

### 7.2 查看订单

```powershell
Invoke-RestMethod `
  -Uri "http://localhost:8000/api/orders?limit=20" `
  -Headers $Headers
```

### 7.3 导出订单

```powershell
Invoke-WebRequest `
  -Uri "http://localhost:8000/api/orders/export?source_platform=KKday" `
  -Headers $Headers `
  -OutFile "$env:TEMP\orders-export.csv"
```

### 7.4 查看订单时间线

```powershell
Invoke-RestMethod `
  -Uri "http://localhost:8000/api/orders/1/timeline" `
  -Headers $Headers
```

### 7.5 同步邮件

```powershell
Invoke-RestMethod `
  -Uri "http://localhost:8000/api/email-accounts/1/sync" `
  -Method Post `
  -Headers $Headers
```

## 8. 验收记录模板

每轮测试建议复制以下表格保存到测试记录中。

| 测试日期 | 测试人 | 环境 | 前端版本/构建 | 后端版本/提交 | 数据目录 |
| --- | --- | --- | --- | --- | --- |
|  |  | 本地 / 演示机 |  |  |  |

| 编号 | 测试项 | 操作摘要 | 预期结果 | 实际结果 | 结论 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 生成测试数据 | 复制正常/异常/变更样例 | 测试目录完整 |  | 通过/失败 |  |
| 2 | 导入正常订单 | 导入 KKday/Klook/Rezio | 订单成功入库 |  | 通过/失败 |  |
| 3 | 异常订单入池 | 导入 invalid 文件 | 异常可见且不阻塞 |  | 通过/失败 |  |
| 4 | 订单变更 | 导入 update 文件 | 变更日志出现 |  | 通过/失败 |  |
| 5 | 邮件同步 | Sync Now | 邮件进入 Inbox |  | 通过/失败 |  |
| 6 | 邮件解析 | 查看 Email Events | 事件生成并识别订单号 |  | 通过/失败 |  |
| 7 | 邮件回写 | 发送取消/改期邮件 | 订单状态/字段更新 |  | 通过/失败 |  |
| 8 | 发件提醒 | Generate Reminders / Send | Outbox 状态正确 |  | 通过/失败 |  |
| 9 | 条件导出 | Dashboard 筛选后导出 | CSV 内容符合筛选 |  | 通过/失败 |  |
| 10 | 订单时间线 | 打开订单详情 | 时间线聚合订单/邮件/履约 |  | 通过/失败 |  |
| 11 | 履约中心 | 筛选 Visa/Fast Track | 结构化字段可见 |  | 通过/失败 |  |
| 12 | 权限 | admin/operator/vendor 登录 | 权限边界正确 |  | 通过/失败 |  |

## 9. 通过标准

本轮测试通过需满足：

1. 正常订单导入成功率为 100%。
2. 异常订单全部进入异常池，不影响正常订单导入。
3. 同订单再次导入不会重复创建订单。
4. 订单变更可在统计页和订单时间线中追踪。
5. 邮件同步后能生成邮件消息和邮件事件。
6. 取消邮件能自动回写订单状态。
7. 常见改期邮件能提取并回写出行日期、人数、航班、备注等字段，无法确认时进入人工审核。
8. 条件导出文件内容与页面筛选条件一致。
9. 客户提醒邮件能生成、发送或保留失败状态。
10. Dashboard、Import、Stats、Fulfillment、Email、Settings 页面无明显阻塞错误。

## 10. 失败处理规则

发现问题时按以下顺序定位：

1. 前端是否已登录，Token 是否过期。
2. 后端 `/health` 是否正常。
3. 平台账号的 `import_dir` 是否正确。
4. 文件是否为 `.csv`、`.xlsx` 或 `.xls`。
5. 文件是否已被同一批次处理过。
6. 邮件账号 IMAP/SMTP 是否连接成功。
7. `EMAIL_ENCRYPTION_KEY` 是否配置。
8. 邮件正文是否包含订单号。
9. 邮件事件是否进入 `manual_review`。
10. 后端日志 `backend/logs/app.log` 与 `backend/logs/error.log` 是否有异常。

连续三次同类失败后，应暂停继续测试，记录复现步骤、输入文件、邮件正文、截图和后端日志，再进行问题修复。

## 11. 附录：常用页面路径

| 页面 | 地址 |
| --- | --- |
| 登录 | `http://localhost:5173/stitch/login.html` |
| Dashboard | `http://localhost:5173/stitch/dashboard.html` |
| Order Import | `http://localhost:5173/stitch/import-export.html` |
| Fulfillment Center | `http://localhost:5173/stitch/fulfillment-center.html` |
| Order Stats | `http://localhost:5173/stitch/order-stats.html` |
| Email Management | `http://localhost:5173/stitch/email-management.html` |
| Settings | `http://localhost:5173/stitch/settings.html` |

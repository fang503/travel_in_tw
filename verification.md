# Verification

## 2026-05-14 日志观测性修复

- 执行者：Codex
- 范围：后端日志 request_id 关联、后台任务 job_run_id、Prometheus 指标端点、日志配置文档、观测性回归测试。

| 验证项 | 命令 | 结果 |
| --- | --- | --- |
| 定向观测性测试 | `python -m pytest tests/test_sync_flow.py -k "request_id_header_is_returned or upload_failure_returns_request_id_and_writes_runtime_log or metrics_endpoint_exposes_http_observability or scheduler_tick_logs_job_run_id" -q` | 通过，4 passed |
| 后端全量测试 | `python -m pytest -q` | 通过，64 passed |

说明：测试过程中存在既有 `datetime.utcnow()` DeprecationWarning，不影响本次日志观测性修复。`python -m pip install -e .[dev]` 暴露的 setuptools flat-layout 包发现问题已在 `backend/pyproject.toml` 中修复；当前 Python 3.14 环境安装 `openai>=1.99.0,<2.0.0` 仍可能受包索引和版本兼容性影响。

- 日期：2026-04-18
- 执行者：Codex

## 本次交付验证结论

- 已完成对当前项目代码、README、测试用例和简易方案的交叉分析。
- 已执行后端自动化测试：`python -m pytest`
- 测试结果：22/22 通过
- 结论：文档中关于当前系统能力的描述与仓库现状一致，可作为项目方沟通和方案交付材料使用。

## 风险说明

- 文档中的商业 KPI、实施排期和资源投入属于建议方案，最终应以甲方确认结果为准。
- AI 智能客服、对客自动沟通、更多平台接入目前属于规划能力，不应在项目方口径中误表述为已上线功能。

---

# 2026-04-27 非邮件功能验证结论

- 执行者：Codex
- 样表来源：`E:\project\travel_in_tw\各平台 EXCEL 範例.csv.xlsx`
- 测试数据目录：`E:\project\travel_in_tw\.codex\non_email_functional_test_20260427_225149\data`

## 结论

- 除邮件逻辑外，本次自动化功能验证通过。
- 非邮件接口级功能验证：29/29 通过。
- 后端回归测试：29/29 通过。
- 前端构建：通过。

## 命令记录

```powershell
cd E:\project\travel_in_tw\backend
python ..\.codex\non_email_functional_test.py
python -m pytest

cd E:\project\travel_in_tw\frontend
npm run build
```

## 未覆盖范围

- 本次按要求排除了邮件生成、邮件接收、邮件解析处理、邮件提醒客户。
- 本次是接口级自动化验证，没有启动浏览器做人工交互式 UI 点击回归。
# Verification - 2026-04-27 multi-device login

Executor: Codex

- Backend targeted auth/session tests: passed, 4/4 selected tests.
- Backend full regression: passed, 32/32 tests.
- Frontend production build: passed with `npm run build`.
- Runtime preview: backend started at `http://127.0.0.1:8000/`; frontend preview started at `http://127.0.0.1:4173/`.
- Browser check: login page loaded successfully in the in-app browser. Authenticated Settings page was not opened because it would require entering credentials in the browser.

Residual risk: the app still emits Python 3.14 `datetime.utcnow()` deprecation warnings across existing services. No functional failures observed.
# 2026-05-09 浏览器控制验证：非邮件、非 AI 功能

- 执行者：Codex
- 测试方案：`docs/非邮件非AI功能浏览器验证测试方案.md`
- 自动化脚本：`.codex/browser_non_email_ai_validation.py`
- 报告目录：`.codex/browser_non_email_ai_validation_20260509_214213`

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 浏览器自动化检查 | 54/54 通过 |
| 浏览器捕获 API 响应 | 103 次 |
| 页面错误 | 0 |
| 邮件接口调用 | 0 |
| AI 接口调用 | 0 |
| 后端补充回归 | 27 passed, 11 deselected |

执行命令：

```powershell
python .codex\browser_non_email_ai_validation.py
```

```powershell
cd backend
python -m pytest tests\test_sync_flow.py -k "not email and not ai and not preprocess and not provider"
```

## 结论

除邮件管理和 AI 功能外，本轮覆盖的认证、平台账号、订单导入、订单查询导出、异常池、统计、用户权限、核心页面加载等接口均符合预期。

## 残留风险

- 浏览器 console 中出现的 401/403 来自权限负向用例，属于预期结果；`net::ERR_FAILED` 来自脚本主动阻断外部字体请求，避免外网字体影响本地验证稳定性。
- 项目仍存在既有 `datetime.utcnow()` 弃用警告，建议另行安排时间字段治理，不影响本轮接口验收。

---

# 2026-05-09 真实 UI E2E 点击验证：非邮件、非 AI 功能

- 执行者：Codex
- 自动化脚本：`.codex/browser_non_email_ai_ui_e2e.py`
- 报告目录：`.codex/browser_non_email_ai_ui_e2e_20260509_222227`

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| UI E2E 点击检查 | 17/17 通过 |
| 浏览器捕获 API 响应 | 295 次 |
| 测试准备/核验 API | 3 次 |
| Console error | 0 |
| Page error | 0 |
| 下载产物 | 2 个 |
| 邮件接口调用 | 0 |
| AI 接口调用 | 0 |
| 后端补充回归 | 27 passed, 11 deselected |

执行命令：

```powershell
python .codex\browser_non_email_ai_ui_e2e.py
```

```powershell
cd backend
python -m pytest tests\test_sync_flow.py -k "not email and not ai and not preprocess and not provider"
```

## 结论

已按用户要求执行真正的浏览器 UI E2E 验证，覆盖登录、设置、平台账号、用户管理、文件上传与处理、异常状态处理、仪表盘筛选与导出、履约中心、订单统计、权限隔离、多会话撤销和修改密码。除邮件管理与 AI 功能外，本轮纳入范围的页面交互和后端接口均符合预期。

## 残留风险

- 脚本使用临时前端副本关闭 AI 设置面板，以保证 Settings 页面不会自动触发 AI 配置接口；项目源码未修改。
- 项目仍存在既有 `datetime.utcnow()` 弃用警告，不影响本轮 UI E2E 验收。
---

# 2026-05-10 导入文件来源标记修复验证

- 执行者：Codex
- 范围：订单导入页上传文件历史、`import_method` 来源标记、手动上传与目录扫描来源区分。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| Python 编译检查 | 通过 |
| 前端脚本语法检查 | 通过 |
| 后端导入同步完整回归 | 45 passed |
| 前端生产构建 | 通过 |
| 后端健康检查 | `{"status":"ok"}` |
| 导入文件接口抽查 | `kkday_orders.csv` 返回 `manual_upload` |

执行命令：

```powershell
python -m py_compile backend\app\services\sync_service.py backend\tests\test_sync_flow.py
node --check frontend\public\stitch\app.js
python -m pytest backend\tests\test_sync_flow.py -q
cd frontend; npm run build
```

## 结论

手动上传文件已按 `manual_upload` 写入并返回；旧版本手动上传但缺少 `import_method` 的历史记录，会通过 `upload_import_file` 审计记录修正为手动上传。目录扫描、手动同步扫描、定时同步扫描仍保留独立来源标记。

## 残留说明

- Codex 内置浏览器控制通道本次连接超时，未完成自动截图验证；已通过后端接口直接确认当前页面数据源返回 `manual_upload`。
- 现有 Python 3.14 `datetime.utcnow()` 弃用警告仍存在，不影响本次功能验证。

---

# 2026-05-10 文件名与指纹导入规则验证

- 执行者：Codex
- 范围：手动上传、定时/手动目录扫描、导入历史最终文件名展示、同名同指纹重复处理。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 手动上传：文件名不存在且指纹不存在 | 通过，保留原始文件名 |
| 手动上传：文件名存在且指纹不存在 | 通过，保存为原文件名加时间戳 |
| 手动上传：文件名不存在但指纹存在 | 通过，允许按新文件名保存 |
| 手动上传：文件名与指纹同时存在 | 通过，接口返回 400 并提示文件已处理过 |
| 定时扫描：文件名与指纹同时存在 | 通过，跳过该文件 |
| 定时扫描：同一路径文件内容变化 | 通过，保存为时间戳文件名并重新同步 |
| 后端导入回归测试 | 48 passed |
| Python 编译检查 | 通过 |

执行命令：
```powershell
python -m pytest backend/tests/test_sync_flow.py -q
python -m compileall backend/app/services/sync_service.py backend/app/api/routes.py
```

## 结论

文件导入历史现在以最终保存到历史区的文件名为准；手动上传和目录扫描共享同一套文件名 + 文件指纹决策逻辑，能够区分固定文件名覆盖、同内容换名上传、完全重复上传三类场景。

---

# 2026-05-10 重复上传原始文件名识别修复验证

- 执行者：Codex
- 范围：手动上传同一份文件、时间戳重命名后的重复识别、旧时间戳历史记录兼容、导入文件分析表兼容字段。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 第一次上传因同名目标文件存在而保存为时间戳文件名 | 通过 |
| 第二次上传同一原始文件名 + 同一文件指纹 | 通过，接口返回 400，提示文件已处理过 |
| 旧历史中仅存在 `原名-时间戳.扩展名` 时重复上传原始文件 | 通过，能从最终文件名推导原始名并拦截 |
| 数据库兼容升级新增 `original_file_name` | 通过 |
| 后端导入回归测试 | 51 passed |
| Python 编译检查 | 通过 |

执行命令：

```powershell
python -m pytest backend/tests/test_sync_flow.py -q
python -m compileall backend/app/services/sync_service.py backend/app/models/import_file_analysis.py backend/app/db/schema.py backend/app/api/routes.py
```

## 结论

重复判断现在不再只看最终保存文件名，而是同时考虑原始上传/扫描文件名、最终保存文件名、文件指纹，以及旧时间戳文件名可推导出的原始文件名。用户多次手动上传同一份文件时，会按预期提示“文件已处理过”，不会继续生成多条时间戳历史记录。

---

# 2026-05-10 履约中心通关/签证导出验证

- 执行者：Codex
- 范围：履约中心按通关服务、签证服务导出 CSV；后端订单导出接口新增履约服务类型、履约状态、履约日期与履约候选过滤。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| Python 语法检查 | 通过 |
| 后端导出与履约结构化定向测试 | 4 passed |
| 前端生产构建 | 通过 |
| 浏览器页面检查 | 通过，履约中心标题右侧显示“导出 CSV”和“刷新”按钮 |

执行命令：
```powershell
python -m py_compile backend\app\services\sync_service.py backend\app\api\routes.py
python -m pytest backend\tests\test_sync_flow.py::test_orders_export_respects_current_filters backend\tests\test_sync_flow.py::test_order_timeline_unifies_order_changes_email_events_and_fulfillment backend\tests\test_sync_flow.py::test_klook_sync_persists_structured_flight_and_contact_fields backend\tests\test_sync_flow.py::test_rezio_sync_persists_travelers_flights_and_fulfillment_fields -q
cd frontend; npm run build
```

## 结论

履约中心现在可以从当前视图导出 CSV：通关服务视图导出 `fast_track`，签证服务视图导出 `visa`，全部视图导出履约候选订单。导出会沿用当前关键词、平台、履约状态和履约日期筛选条件。

---

# 2026-05-11 订单统计完整订单 CSV 导出验证

- 执行者：Codex
- 范围：订单统计页 CSV 导出结构优化。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 统计页筛选参数复用到订单导出 | 通过 |
| `change_type` 按订单变更类型筛选订单明细 | 通过 |
| CSV 不再导出变更历史结构 | 通过 |
| 完整订单字段表头存在 | 通过 |
| 后端全量测试 | 52 passed |
| 前端构建与静态脚本语法检查 | 通过 |

执行命令：

```powershell
cd E:\project\travel_in_tw\backend
python -m pytest tests/test_sync_flow.py -k "order_stats or orders_export"
python -m pytest

cd E:\project\travel_in_tw\frontend
npm run build
node --check public/stitch/app.js
```

## 结论

订单统计页导出的 CSV 已改为完整订单明细：一行一笔订单，沿用当前预订日期、出行日期、平台和变更类型筛选条件。导出文件不再包含 `recent_order_changes`、`created_at/change_type/change_summary` 这类变更历史分段。

---

# 2026-05-11 订单统计 XLSX 数据导出验证

- 执行者：Codex
- 范围：订单统计页面导出按钮与文件格式调整。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 按 `export_format=xlsx` 返回 XLSX | 通过 |
| XLSX 工作表名称、表头和订单行可读取 | 通过 |
| 统计页按钮文案改为导出数据 | 通过 |
| 统计页下载文件后缀改为 `.xlsx` | 通过 |
| 后端全量测试 | 52 passed |
| 前端构建与静态脚本语法检查 | 通过 |

执行命令：

```powershell
cd E:\project\travel_in_tw\backend
python -m py_compile app/services/order_export_service.py app/api/routes.py
python -m pytest tests/test_sync_flow.py -k "orders_export or order_stats"
python -m pytest

cd E:\project\travel_in_tw\frontend
npm run build
node --check public/stitch/app.js
```

## 结论

订单统计页按钮已从“导出 CSV”改为“导出数据”，点击后导出 XLSX 工作簿。订单中心、履约中心等未指定 `export_format=xlsx` 的场景仍保持原 CSV 行为。

---

# 2026-05-11 履约中心 XLSX 导出验证

- 执行者：Codex
- 范围：将履约中心“导出 CSV”改为“导出数据”，并将履约导出从 CSV 改为 XLSX。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 全部视图导出 | 通过，XLSX 包含“通关服务”和“签证服务”两张工作表 |
| 通关服务视图导出 | 通过，XLSX 仅包含“通关服务”一张工作表 |
| 签证服务视图导出 | 通过，XLSX 仅包含“签证服务”一张工作表 |
| Python 语法检查 | 通过 |
| 后端定向测试 | 4 passed |
| 前端生产构建 | 通过 |
| 浏览器按钮文案检查 | 通过，履约中心按钮显示“导出数据” |

执行命令：
```powershell
python -m py_compile backend\app\services\order_export_service.py backend\app\api\routes.py backend\app\services\sync_service.py
python -m pytest backend\tests\test_sync_flow.py::test_orders_export_respects_current_filters backend\tests\test_sync_flow.py::test_order_timeline_unifies_order_changes_email_events_and_fulfillment backend\tests\test_sync_flow.py::test_klook_sync_persists_structured_flight_and_contact_fields backend\tests\test_sync_flow.py::test_rezio_sync_persists_travelers_flights_and_fulfillment_fields -q
cd frontend; npm run build
```

## 结论

履约中心导出已改为 XLSX 文件。导出范围按履约服务视图决定：全部视图同时导出通关服务和签证服务，并分别放入两个工作表；通关服务或签证服务视图只导出对应单一工作表。

---

# 2026-05-11 订单统计默认订购时间验证

- 执行者：Codex
- 范围：订单统计页面默认筛选条件与订单数据导出范围一致性。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 页面首次进入默认订购时间 | 通过，开始日期为 `2026-04-12`，结束日期为 `2026-05-11` |
| 点击重置后的订购时间 | 通过，恢复为 `2026-04-12` 至 `2026-05-11` |
| 出行时间默认值 | 通过，保持为空 |
| 前端静态脚本语法检查 | 通过 |
| 前端生产构建 | 通过 |
| Diff 空白检查 | 通过 |

执行命令：
```powershell
node --check frontend/public/stitch/app.js
cd frontend; npm run build
git diff --check
```

浏览器验证：
```text
http://127.0.0.1:5173/stitch/order-stats.html
登录账号：admin / admin123456
默认订购时间：2026-04-12 至 2026-05-11
```

## 结论

订单统计页现在默认带订单订购时间筛选，范围为最近 30 天。导出订单数据会复用当前页面表单中的订购时间；如果用户手动清空默认日期，则导出不再带订购时间范围，可用于导出全部订单数据。

---

# 2026-05-12 设置页平台账号区块合并验证

- 执行者：Codex
- 范围：设置页管理工作区中“权限拓扑”与“平台账号”两个平台账号相关区块合并。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 管理员视图平台账号区块数量 | 通过，平台账号信息合并为一个面板 |
| 平台账号面板标题 | 通过，未出现 `undefined` |
| 账号数量与只读范围摘要 | 通过，保留在合并后的平台账号面板顶部 |
| 平台账号编辑入口 | 通过，账号列表中仍保留编辑操作 |
| 独立权限拓扑面板 | 通过，管理员视图不再单独显示 |
| 前端静态脚本语法检查 | 通过 |
| 前端生产构建 | 通过 |
| Diff 空白检查 | 通过 |

执行命令：
```powershell
node --check frontend/public/stitch/app.js
cd frontend; npm run build
git diff --check
```

浏览器验证：
```text
http://127.0.0.1:5173/stitch/settings.html
登录账号：admin / admin123456
合并后首个管理区块：平台账号
```

## 结论

设置页中原本分开的“权限拓扑”和“平台账号”已在管理员视图中合并为单个平台账号面板。该面板同时展示账号数量、只读范围、创建/编辑表单和账号列表，减少了重复卡片和上下滚动冗余。

---

# 2026-05-12 设置页 AI 配置独立开关验证
- 执行者：Codex
- 范围：设置页“启用 AI 订单处理”和“启用 AI 邮件解析”从同一总开关拆分为互相独立的配置项。

## 执行结果

| 验证项 | 结果 |
| --- | --- |
| 前端开关 DOM | 通过，订单开关为 `order_enabled`，邮件开关为 `email_enabled` |
| 前端联动逻辑 | 通过，已移除旧的 `data-ai-linked-enabled` 与同步函数 |
| 浏览器交互验证 | 通过，切换订单开关不会改变邮件开关，切换邮件开关不会改变订单开关 |
| 后端 API 字段 | 通过，读写接口返回 `enabled`、`order_enabled`、`email_enabled` |
| 订单 AI 预处理分流 | 通过，仅受 `order_enabled` 控制 |
| 邮件 AI 解析分流 | 通过，仅受 `email_enabled` 控制 |
| 前端静态脚本语法检查 | 通过 |
| 前端生产构建 | 通过 |
| 后端定向测试 | 通过，5 passed |
| Diff 空白检查 | 通过 |

执行命令：
```powershell
python -m py_compile backend\app\models\ai_preprocess_setting.py backend\app\schemas\ai_preprocess_setting.py backend\app\services\ai_preprocess_settings_service.py backend\app\services\ai_import_preprocess_service.py backend\app\services\email_parser_service.py backend\app\db\schema.py backend\app\api\routes.py
node --check frontend/public/stitch/app.js
cd frontend; npm run build
python -m pytest backend\tests\test_sync_flow.py -k "ai_preprocess_settings or ai_model_options or email_ai_fallback or upload_can_use_ai_preprocess" -q
git diff --check
```

浏览器验证：
```text
http://127.0.0.1:5173/stitch/settings.html
登录账号：admin / admin123456
验证结果：order_enabled=false、email_enabled=true 时保持独立；随后 email_enabled=false 不会反向改动 order_enabled。
```

## 结论

此前两个 AI 配置会同时开关，是因为前端把两个 checkbox 绑定到同一个 `enabled` 状态并用同步函数强制联动，后端也只保存一个总开关。现在配置已拆分为订单 AI 与邮件 AI 两个独立字段，`enabled` 仅作为兼容汇总值保留。

---

# 2026-05-13 上线前最终测试数据提供清单验证

- 执行者：Codex
- 范围：面向甲方沟通的最终测试数据提供清单。

## 验证结果

| 验证项 | 结果 |
| --- | --- |
| 正式沟通文档 | 通过，已生成 `docs/上线前最终测试数据提供清单.md` |
| 订单文件要求 | 通过，覆盖正常新增、更新、取消/改期、最小数据量 |
| 异常/报错文件要求 | 通过，覆盖缺少订单号、缺少产品、日期异常、平台报错文件说明 |
| 字段名和字段含义 | 通过，覆盖统一订单字段、KKday、Klook、Rezio 销售报告和旅客资讯字段 |
| 旅游平台邮件内容 | 通过，覆盖 `.eml`、发件域名、主题、正文、事件类型、预期回写字段 |
| 预期结果格式 | 通过，包含订单文件预期结果和邮件解析预期结果 |

## 结论

本次交付为文档类成果，未涉及业务代码改动。静态内容检查通过，可直接用于和甲方沟通上线前最终测试数据准备事项。

---

# 2026-05-14 测试数据清单异常文件口径复核

- 执行者：Codex
- 范围：复核 `docs/上线前最终测试数据提供清单.md` 中是否应要求甲方提供异常与报错文件。

## 复核结论

| 项目 | 结论 |
| --- | --- |
| 异常订单文件 | 不要求甲方提供；由项目方基于标准订单文件派生生成 |
| 平台原生报错文件 | 仅作为可选补充；只有甲方要求系统识别这类文件时才提供 |
| 标准订单文件 | 仍为甲方必须提供的核心数据 |
| 字段说明与平台邮件 | 仍为甲方必须提供，用于确认真实字段含义和邮件解析规则 |

## 文档调整

已将文档中的“异常与报错文件提供要求”调整为“异常测试文件生成与平台报错文件可选说明”，并删除甲方必须提供异常订单文件的口径。当前文档明确说明：缺少订单号、缺少商品名、日期格式异常、sheet 缺失、未知状态等异常场景由项目方从标准订单文件构造。

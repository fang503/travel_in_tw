# 台湾旅游订单自动化桌面系统 MVP

本项目实现了一个可本地演示的 MVP：

- `backend/`：FastAPI + SQLAlchemy + APScheduler，负责目录扫描、订单解析、落库、异常池和任务记录。
- `frontend/`：React + TypeScript 工作台，负责登录、平台目录配置、手动同步和数据查看。
- `sample_data/`：本地 mock 的 CSV / Excel 导入文件。
- `docker-compose.yml`：本地 PostgreSQL / Redis 编排。

## 本地运行

### 1. 启动后端

```bash
cd backend
python -m pip install -e .[dev]
python -m uvicorn app.main:app --reload --port 8000
```

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

### 3. 演示流程

1. 使用 `admin / admin` 登录。
2. 新建一个平台账号，目录指向 `E:\project\travel_in_tw\sample_data`。
3. 选择账号后点击“立即执行同步”。
4. 查看订单中心、导入批次、异常池和任务执行记录。

## Mock Excel 数据

`sample_data/` 目录已提供可直接导入的 Excel 文件：

- `kkday_orders.xlsx`：KKday 正常订单
- `klook_orders.xlsx`：Klook 正常订单
- `rezio_orders.xlsx`：Rezio 正常订单，包含销售报表与旅客信息双工作表
- `kkday_invalid.xlsx`：KKday 异常订单，覆盖缺少订单号、缺少联系人
- `klook_invalid.xlsx`：Klook 异常订单，覆盖缺少产品名称、日期异常
- `rezio_invalid.xlsx`：Rezio 异常订单，覆盖缺少订单编号入池
- `kkday_orders_update.xlsx`：用于测试同订单更新、改期与金额变化

建议测试方法：

1. 先只保留 `kkday_orders.xlsx`、`klook_orders.xlsx` 或 `rezio_orders.xlsx`，验证新增导入。
2. 再只保留 `kkday_invalid.xlsx`、`klook_invalid.xlsx` 或 `rezio_invalid.xlsx`，验证异常入池。
3. 最后只保留 `kkday_orders_update.xlsx`，验证同订单更新与变更日志。

## 已实现能力

- KKday / Klook / Rezio Excel/CSV 解析
- 文件指纹去重
- 订单唯一键 Upsert
- 订单变更日志
- 异常池记录
- 手动同步
- APScheduler 定时轮询
- React 工作台页面

## 当前限制

- 当前机器未安装 Rust / Cargo，因此还没有生成 Tauri 原生打包产物。
- MVP 未包含欢迎邮件、AI 分析、智能客服、PDF/OCR。

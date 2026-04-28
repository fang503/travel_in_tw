import csv
import shutil
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import main as app_main
from app.db import session as db_session
from app.db.base import Base


KKDAY_HEADERS = [
    "訂單編號",
    "供應商訂單編號",
    "訂單狀態",
    "出發日期",
    "訂購日期",
    "商品編號",
    "商品名稱",
    "套餐名稱",
    "規格一",
    "規格二",
    "規格三",
    "場次",
    "候補場次",
    "數量",
    "成人",
    "兒童",
    "單位",
    "訂購人",
    "訂購人國籍",
    "聯絡信箱",
    "訂購人電話",
    "導覽語言",
    "備註",
]

KLOOK_HEADERS = [
    "订票時間",
    "使用時間",
    "訂單編號",
    "訂單來源",
    "活動名稱",
    "方案名稱",
    "預訂人姓名",
    "單位",
    "單價 (TWD)",
    "預訂天數",
    "訂單狀態",
    "備註",
    "10010008-手機號碼",
    "10502437-通訊軟體＋帳號(LINE ID｜WhatsApp｜Wechat｜信箱 )",
    "10502436-航班編號",
]

SAMPLE_DATA_DIR = Path(__file__).resolve().parents[2] / "sample_data"


@pytest.fixture(scope="session")
def isolated_database() -> Iterator[None]:
    temp_dir = Path(tempfile.mkdtemp(prefix="travel-order-tests-", dir=Path.cwd()))
    test_db_path = temp_dir / "test_travel_orders.db"
    test_engine = create_engine(
        f"sqlite:///{test_db_path}",
        future=True,
        connect_args={"check_same_thread": False},
    )
    test_session_local = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
        future=True,
    )

    original_engine = db_session.engine
    original_session_local = db_session.SessionLocal
    original_main_engine = app_main.engine
    original_main_session_local = app_main.SessionLocal

    db_session.engine = test_engine
    db_session.SessionLocal = test_session_local
    app_main.engine = test_engine
    app_main.SessionLocal = test_session_local

    try:
        yield
    finally:
        db_session.engine = original_engine
        db_session.SessionLocal = original_session_local
        app_main.engine = original_main_engine
        app_main.SessionLocal = original_main_session_local
        test_engine.dispose()
        shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture(autouse=True)
def reset_database(isolated_database: None) -> Iterator[None]:
    Base.metadata.drop_all(bind=db_session.engine)
    Base.metadata.create_all(bind=db_session.engine)
    yield
    Base.metadata.drop_all(bind=db_session.engine)


@pytest.fixture
def client(isolated_database: None) -> Iterator[TestClient]:
    with TestClient(app_main.app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    login_resp = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123456"},
    )
    assert login_resp.status_code == 200
    return {"Authorization": f"Bearer {login_resp.json()['token']}"}


def write_kkday_csv(path: Path, rows: list[list[object]]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["訂單資訊"] + [""] * (len(KKDAY_HEADERS) - 1))
        writer.writerow(KKDAY_HEADERS)
        writer.writerows(rows)


def write_klook_csv(path: Path, rows: list[list[object]]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(KLOOK_HEADERS)
        writer.writerows(rows)


@pytest.fixture
def sample_dir() -> Iterator[Path]:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    write_kkday_csv(
        tmp_dir / "kkday_orders.csv",
        [
            [
                "26KKTEST001",
                "",
                "已處理",
                "2026-05-01",
                "2026-04-01 10:00 (GMT+8)",
                "151817",
                "越南電子簽證代辦服務",
                "越南電子簽證【急件】代辦服務 E-VISA｜保證通過",
                "方案項目：90天單次",
                "",
                "",
                "",
                "",
                "2",
                "2",
                "0",
                "人",
                "王小明",
                "TW",
                "ming@example.com",
                "0911000111",
                "",
                "VIP",
            ],
            [
                "26KKTEST002",
                "",
                "已處理",
                "2026-05-02",
                "2026-04-02 12:30 (GMT+8)",
                "166720",
                "越南國際機場出入境優先通關",
                "優先通關｜入境越南",
                "使用機場：胡志明新山國際機場(SGN)",
                "",
                "",
                "",
                "",
                "3",
                "2",
                "1",
                "人",
                "林小美",
                "JP",
                "mei@example.com",
                "0922000222",
                "",
                "",
            ],
        ],
    )
    yield tmp_dir
    shutil.rmtree(tmp_dir, ignore_errors=True)


@pytest.fixture
def invalid_sample_dir() -> Iterator[Path]:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    write_klook_csv(
        tmp_dir / "klook_orders.csv",
        [
            [
                "2026-04-13 15:18:59",
                "2026-05-10 00:00:00",
                "",
                "Klook",
                "越南優先通關",
                "河內入境",
                "王小明",
                "大人",
                "449.00",
                "1",
                "已確認",
                "",
                "0911222333",
                "line:test",
                "JL751",
            ],
            [
                "2026-04-13 15:20:00",
                "not-a-date",
                "BXT999001",
                "Klook",
                "",
                "河內入境",
                "",
                "大人",
                "449.00",
                "1",
                "已確認",
                "",
                "",
                "",
                "JL751",
            ],
        ],
    )
    yield tmp_dir
    shutil.rmtree(tmp_dir, ignore_errors=True)


@pytest.fixture
def rezio_sample_dir() -> Iterator[Path]:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    source_workbook = SAMPLE_DATA_DIR / "rezio_orders.xlsx"
    target_workbook = tmp_dir / source_workbook.name
    shutil.copy2(source_workbook, target_workbook)
    yield tmp_dir
    shutil.rmtree(tmp_dir, ignore_errors=True)


@pytest.fixture
def rezio_invalid_sample_dir() -> Iterator[Path]:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    source_workbook = SAMPLE_DATA_DIR / "rezio_invalid.xlsx"
    target_workbook = tmp_dir / source_workbook.name
    shutil.copy2(source_workbook, target_workbook)
    yield tmp_dir
    shutil.rmtree(tmp_dir, ignore_errors=True)


@pytest.fixture
def klook_sample_dir() -> Iterator[Path]:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    project_root = Path(__file__).resolve().parents[2]
    source_workbook = next(
        path
        for path in project_root.iterdir()
        if path.name.endswith(".xlsx") and "EXCEL" in path.name and not path.name.startswith("~$")
    )
    target_workbook = tmp_dir / "klook_orders.xlsx"
    workbook = load_workbook(source_workbook)
    target_order_id = "BXT207093"

    for sheet in list(workbook.worksheets):
        if "KLOOK" not in sheet.title.upper():
            workbook.remove(sheet)
            continue

        header = [cell.value for cell in sheet[1]]
        order_column_index = next(
            index
            for index, value in enumerate(header, start=1)
            if value and "訂單編號" in str(value)
        )

        rows_to_keep = [1]
        for row_index in range(2, sheet.max_row + 1):
            order_value = sheet.cell(row=row_index, column=order_column_index).value
            if str(order_value).strip() == target_order_id:
                rows_to_keep.append(row_index)

        for row_index in range(sheet.max_row, 0, -1):
            if row_index not in rows_to_keep:
                sheet.delete_rows(row_index)

    workbook.save(target_workbook)
    yield tmp_dir
    shutil.rmtree(tmp_dir, ignore_errors=True)

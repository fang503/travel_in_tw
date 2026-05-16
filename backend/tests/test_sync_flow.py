from pathlib import Path
import csv
import hashlib
import logging
import shutil
import tempfile
from datetime import datetime
from io import BytesIO, StringIO

from fastapi.testclient import TestClient
from openpyxl import load_workbook
from sqlalchemy import create_engine, inspect, select, text

from app.services.ai_import_preprocess_service import AIPreprocessDecision, AISheetDecision
from app.services.ai_preprocess_settings_service import get_effective_ai_runtime_config, resolve_ai_base_url
from app.services.ai_usage_service import record_ai_completion, update_ai_usage_acceptance
from app.db.schema import ensure_compatible_schema
from app.services.parsers import KKDAY_REQUIRED_COLUMNS


class FakeCompletionUsage:
    def __init__(self, prompt_tokens: int, completion_tokens: int, total_tokens: int) -> None:
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.total_tokens = total_tokens


class FakeCompletion:
    def __init__(self, prompt_tokens: int, completion_tokens: int, total_tokens: int) -> None:
        self.usage = FakeCompletionUsage(prompt_tokens, completion_tokens, total_tokens)


class FakeMessage:
    def __init__(self, content: str | None) -> None:
        self.content = content


class FakeChoice:
    def __init__(self, content: str | None) -> None:
        self.message = FakeMessage(content)


class FakeChatCompletion(FakeCompletion):
    def __init__(self, content: str | None, prompt_tokens: int = 100, completion_tokens: int = 20) -> None:
        super().__init__(prompt_tokens, completion_tokens, prompt_tokens + completion_tokens)
        self.choices = [FakeChoice(content)]


def login_as(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post("/api/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def test_sync_flow_creates_orders(client: TestClient, auth_headers: dict[str, str], sample_dir: Path) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "KKday 主账号",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    platform_account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": platform_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200
    assert sync_resp.json()["created_orders"] == 2

    orders_resp = client.get("/api/orders", headers=auth_headers)
    assert orders_resp.status_code == 200
    orders = orders_resp.json()
    assert len(orders) == 2
    assert orders[0]["pax"] in {2, 3}


def test_invalid_rows_enter_exception_pool(
    client: TestClient,
    auth_headers: dict[str, str],
    invalid_sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Klook 账号",
            "source_platform": "Klook",
            "import_dir": str(invalid_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200
    assert sync_resp.json()["exception_count"] >= 1

    exceptions_resp = client.get("/api/import-exceptions", headers=auth_headers)
    assert exceptions_resp.status_code == 200
    assert len(exceptions_resp.json()) >= 1

    exception_id = exceptions_resp.json()[0]["id"]
    resolve_resp = client.patch(
        f"/api/import-exceptions/{exception_id}",
        json={"status": "resolved", "note": "样例异常已确认"},
        headers=auth_headers,
    )
    assert resolve_resp.status_code == 200
    assert resolve_resp.json()["status"] == "resolved"
    assert resolve_resp.json()["resolution_note"] == "样例异常已确认"
    assert resolve_resp.json()["resolved_by"] == "admin"
    assert resolve_resp.json()["resolved_at"] is not None

    reopen_resp = client.patch(
        f"/api/import-exceptions/{exception_id}",
        json={"status": "open", "note": "重新检查"},
        headers=auth_headers,
    )
    assert reopen_resp.status_code == 200
    assert reopen_resp.json()["status"] == "open"
    assert reopen_resp.json()["resolved_by"] is None
    assert reopen_resp.json()["resolved_at"] is None


def test_rezio_workbook_is_grouped_into_single_order(
    client: TestClient,
    auth_headers: dict[str, str],
    rezio_sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Rezio 主账号",
            "source_platform": "Rezio",
            "import_dir": str(rezio_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    platform_account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": platform_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200
    assert sync_resp.json()["created_orders"] == 1

    orders_resp = client.get("/api/orders", headers=auth_headers)
    orders = orders_resp.json()
    assert len(orders) == 1
    assert orders[0]["source_platform"] == "Rezio"
    assert orders[0]["pax"] == 2
    assert orders[0]["raw_payload"]["travellers"][0]["passport_name"] == "LUO MING"


def test_rezio_invalid_sample_enters_exception_pool(
    client: TestClient,
    auth_headers: dict[str, str],
    rezio_invalid_sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Rezio 异常账号",
            "source_platform": "Rezio",
            "import_dir": str(rezio_invalid_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200
    assert sync_resp.json()["created_orders"] == 0
    assert sync_resp.json()["exception_count"] >= 1

    exceptions_resp = client.get("/api/import-exceptions", headers=auth_headers)
    assert exceptions_resp.status_code == 200
    exceptions = exceptions_resp.json()
    assert exceptions
    assert any(item["exception_type"] == "missing_order_id" for item in exceptions)


def test_can_upload_import_file(client: TestClient, auth_headers: dict[str, str]) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Upload Test Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("uploaded.csv", b"order no,customer name,product name\nU-001,Tester,Trip", "text/csv")},
        headers=auth_headers,
    )
    assert upload_resp.status_code == 200
    assert upload_resp.json()["file_name"].startswith("uploaded")
    assert upload_resp.json()["import_method"] == "manual_upload"

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert len(files_resp.json()) == 1
    assert files_resp.json()[0]["import_method"] == "manual_upload"
    assert Path(files_resp.json()[0]["file_path"]).parent != import_dir
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_upload_history_works_without_account_import_dir(client: TestClient, auth_headers: dict[str, str]) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Upload Only Account",
            "source_platform": "KKday",
            "import_dir": "",
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("upload-only.csv", b"order no,customer name,product name\nU-001,Tester,Trip", "text/csv")},
        headers=auth_headers,
    )
    assert upload_resp.status_code == 200
    payload = upload_resp.json()
    assert payload["import_method"] == "manual_upload"
    assert "import-uploads" in payload["file_path"]

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    files = files_resp.json()
    assert len(files) == 1
    assert files[0]["file_name"].startswith("upload-only")
    assert files[0]["import_method"] == "manual_upload"


def test_legacy_upload_audit_marks_history_as_manual_upload(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    from app.db import session as db_session
    from app.models import AuditLog, ImportFileAnalysis

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    upload_path = tmp_dir / "kkday_orders.csv"
    shutil.copy2(sample_dir / "kkday_orders.csv", upload_path)
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Legacy Upload Audit Account",
            "source_platform": "KKday",
            "import_dir": "",
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    with db_session.SessionLocal() as db:
        db.add(
            ImportFileAnalysis(
                platform_account_id=account_id,
                file_name=upload_path.name,
                file_path=str(upload_path),
                file_fingerprint=hashlib.sha256(upload_path.read_bytes()).hexdigest(),
                analysis_status="unimportable",
                import_method="directory_scan",
                summary="无法导入",
            )
        )
        db.add(
            AuditLog(
                actor="system",
                action="upload_import_file",
                target_type="platform_account",
                target_id=str(account_id),
                detail={"file_name": upload_path.name, "path": str(upload_path)},
                message=f"上传导入文件 {upload_path.name}",
            )
        )
        db.commit()

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    files = files_resp.json()
    assert len(files) == 1
    assert files[0]["file_name"] == upload_path.name
    assert files[0]["import_method"] == "manual_upload"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_manual_upload_method_is_not_downgraded_by_directory_scan(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    from app.db import session as db_session
    from app.models import ImportFileAnalysis, PlatformAccount
    from app.services.sync_service import ensure_import_file_analysis

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    upload_path = tmp_dir / "kkday_orders.csv"
    shutil.copy2(sample_dir / "kkday_orders.csv", upload_path)
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Manual Upload Priority Account",
            "source_platform": "KKday",
            "import_dir": str(tmp_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    with db_session.SessionLocal() as db:
        account = db.get(PlatformAccount, account_id)
        ensure_import_file_analysis(
            db,
            account,
            upload_path,
            hashlib.sha256(upload_path.read_bytes()).hexdigest(),
            import_method="manual_upload",
        )
        ensure_import_file_analysis(
            db,
            account,
            upload_path,
            hashlib.sha256(upload_path.read_bytes()).hexdigest(),
            import_method="manual_scan",
        )
        analysis = db.scalar(
            select(ImportFileAnalysis).where(
                ImportFileAnalysis.platform_account_id == account_id,
                ImportFileAnalysis.file_path == str(upload_path),
            )
        )
        assert analysis.import_method == "manual_upload"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_platform_account_can_update_and_delete(client: TestClient, auth_headers: dict[str, str]) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()

    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Editable Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    account_id = create_resp.json()["id"]

    update_resp = client.put(
        f"/api/platform-accounts/{account_id}",
        json={
            "name": "Edited Account",
            "source_platform": "Rezio",
            "import_dir": str(import_dir / "edited"),
            "sync_interval_minutes": 120,
            "template_version": "v1",
            "is_active": False,
        },
        headers=auth_headers,
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Edited Account"
    assert update_resp.json()["source_platform"] == "Rezio"
    assert update_resp.json()["sync_interval_minutes"] == 120
    assert update_resp.json()["is_active"] is False

    list_resp = client.get("/api/platform-accounts", headers=auth_headers)
    assert list_resp.status_code == 200
    assert any(item["id"] == account_id and item["name"] == "Edited Account" for item in list_resp.json())

    delete_resp = client.delete(f"/api/platform-accounts/{account_id}", headers=auth_headers)
    assert delete_resp.status_code == 200

    after_delete_resp = client.get("/api/platform-accounts", headers=auth_headers)
    assert after_delete_resp.status_code == 200
    assert all(item["id"] != account_id for item in after_delete_resp.json())
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_same_name_new_fingerprint_upload_creates_timestamped_file(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Duplicate Upload Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    first_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("same.csv", b"order no,customer name,product name\nU-001,Tester,Trip", "text/csv")},
        headers=auth_headers,
    )
    second_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("same.csv", b"order no,customer name,product name\nU-002,Tester,Trip", "text/csv")},
        headers=auth_headers,
    )

    assert first_resp.status_code == 200
    assert second_resp.status_code == 200
    assert first_resp.json()["fingerprint"] != second_resp.json()["fingerprint"]
    assert first_resp.json()["file_name"] != second_resp.json()["file_name"]
    assert second_resp.json()["file_name"].startswith("same-")

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert len(files_resp.json()) == 2
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_same_name_same_fingerprint_upload_is_rejected(client: TestClient, auth_headers: dict[str, str]) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Duplicate Sync Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    sample_path = Path(__file__).resolve().parents[1] / "kkday_orders.csv"
    payload = sample_path.read_bytes()

    first_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("same.csv", payload, "text/csv")},
        headers=auth_headers,
    )
    second_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("same.csv", payload, "text/csv")},
        headers=auth_headers,
    )
    assert first_upload.status_code == 200
    assert second_upload.status_code == 400
    assert "已处理过" in second_upload.json()["detail"]

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert len(files_resp.json()) == 1
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_timestamped_duplicate_upload_is_rejected_by_original_name(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Timestamped Duplicate Upload Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    upload_history_dir = import_dir / ".stitch-upload-history" / str(account_id)
    upload_history_dir.mkdir(parents=True)
    (upload_history_dir / "same.csv").write_bytes(b"stale local file")
    payload = b"order no,customer name,product name\nU-001,Tester,Trip"

    first_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("same.csv", payload, "text/csv")},
        headers=auth_headers,
    )
    second_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("same.csv", payload, "text/csv")},
        headers=auth_headers,
    )

    assert first_upload.status_code == 200
    assert first_upload.json()["file_name"].startswith("same-")
    assert second_upload.status_code == 400
    assert "\u5df2\u5904\u7406\u8fc7" in second_upload.json()["detail"]

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert len(files_resp.json()) == 1
    assert files_resp.json()[0]["file_name"] == first_upload.json()["file_name"]
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_legacy_timestamped_duplicate_upload_is_rejected_by_derived_original_name(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    from app.db import session as db_session
    from app.models import ImportFileAnalysis

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Legacy Timestamped Duplicate Upload Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    upload_history_dir = import_dir / ".stitch-upload-history" / str(account_id)
    upload_history_dir.mkdir(parents=True)
    existing_file = upload_history_dir / "same-20260510093800976066.csv"
    payload = b"order no,customer name,product name\nU-001,Tester,Trip"
    existing_file.write_bytes(payload)
    fingerprint = hashlib.sha256(payload).hexdigest()
    with db_session.SessionLocal() as db:
        db.add(
            ImportFileAnalysis(
                platform_account_id=account_id,
                file_name=existing_file.name,
                file_path=str(existing_file),
                file_fingerprint=fingerprint,
                analysis_status="unimportable",
                import_method="manual_upload",
                summary="",
                transformed=False,
            )
        )
        db.commit()

    duplicate_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("same.csv", payload, "text/csv")},
        headers=auth_headers,
    )

    assert duplicate_upload.status_code == 400
    assert "\u5df2\u5904\u7406\u8fc7" in duplicate_upload.json()["detail"]

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert len(files_resp.json()) == 1
    assert files_resp.json()[0]["file_name"] == existing_file.name
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_different_name_same_fingerprint_upload_is_allowed(client: TestClient, auth_headers: dict[str, str]) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Same Fingerprint Different Name Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    payload = b"order no,customer name,product name\nU-001,Tester,Trip"

    first_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("first.csv", payload, "text/csv")},
        headers=auth_headers,
    )
    second_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("second.csv", payload, "text/csv")},
        headers=auth_headers,
    )

    assert first_resp.status_code == 200
    assert second_resp.status_code == 200
    assert first_resp.json()["fingerprint"] == second_resp.json()["fingerprint"]
    assert first_resp.json()["file_name"] == "first.csv"
    assert second_resp.json()["file_name"] == "second.csv"

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert {item["file_name"] for item in files_resp.json()} == {"first.csv", "second.csv"}
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_same_path_new_fingerprint_syncs_again(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    target_file = import_dir / "fixed_name.csv"
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Fingerprint Resync Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    sample_payload = (sample_dir / "kkday_orders.csv").read_text(encoding="utf-8-sig")
    target_file.write_text(
        sample_payload.replace("26KKTEST001", "FP-001").replace("26KKTEST002", "FP-002"),
        encoding="utf-8-sig",
    )
    first_sync = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "scheduled"},
        headers=auth_headers,
    )
    assert first_sync.status_code == 200
    assert first_sync.json()["created_orders"] == 2

    target_file.write_text(
        sample_payload.replace("26KKTEST001", "FP-003").replace("26KKTEST002", "FP-004"),
        encoding="utf-8-sig",
    )
    second_sync = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "scheduled"},
        headers=auth_headers,
    )
    assert second_sync.status_code == 200
    assert second_sync.json()["created_orders"] == 2

    orders_resp = client.get("/api/orders", params={"platform_account_id": account_id}, headers=auth_headers)
    assert orders_resp.status_code == 200
    order_ids = {item["platform_order_id"] for item in orders_resp.json()}
    assert {"FP-001", "FP-002", "FP-003", "FP-004"}.issubset(order_ids)

    batches_resp = client.get("/api/import-batches", params={"platform_account_id": account_id}, headers=auth_headers)
    assert batches_resp.status_code == 200
    batches = batches_resp.json()
    assert len(batches) == 2
    batch_names = {item["file_name"] for item in batches}
    assert "fixed_name.csv" in batch_names
    assert any(item.startswith("fixed_name-") for item in batch_names)
    assert len({item["file_fingerprint"] for item in batches}) == 2

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    history_names = {item["file_name"] for item in files_resp.json()}
    assert "fixed_name.csv" in history_names
    assert any(item.startswith("fixed_name-") for item in history_names)
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_import_lists_are_scoped_to_selected_platform_account(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
    rezio_sample_dir: Path,
) -> None:
    kkday_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Scoped KKday",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    rezio_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Scoped Rezio",
            "source_platform": "Rezio",
            "import_dir": str(rezio_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    kkday_account_id = kkday_resp.json()["id"]
    rezio_account_id = rezio_resp.json()["id"]

    kkday_sync = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": kkday_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    rezio_sync = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": rezio_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert kkday_sync.status_code == 200
    assert rezio_sync.status_code == 200

    kkday_batches = client.get(
        "/api/import-batches",
        params={"platform_account_id": kkday_account_id},
        headers=auth_headers,
    )
    rezio_batches = client.get(
        "/api/import-batches",
        params={"platform_account_id": rezio_account_id},
        headers=auth_headers,
    )
    kkday_tasks = client.get(
        "/api/task-runs",
        params={"platform_account_id": kkday_account_id},
        headers=auth_headers,
    )
    rezio_tasks = client.get(
        "/api/task-runs",
        params={"platform_account_id": rezio_account_id},
        headers=auth_headers,
    )

    assert kkday_batches.status_code == 200
    assert rezio_batches.status_code == 200
    assert {item["platform_account_id"] for item in kkday_batches.json()} == {kkday_account_id}
    assert {item["platform_account_id"] for item in rezio_batches.json()} == {rezio_account_id}
    assert {item["platform_account_id"] for item in kkday_tasks.json()} == {kkday_account_id}
    assert {item["platform_account_id"] for item in rezio_tasks.json()} == {rezio_account_id}


def test_empty_import_dir_does_not_scan_working_directory(client: TestClient, auth_headers: dict[str, str]) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Empty Directory Account",
            "source_platform": "KKday",
            "import_dir": "",
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    account_id = create_resp.json()["id"]

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert files_resp.json() == []


def test_import_file_history_excludes_unscanned_directory_files(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    shutil.copy2(sample_dir / "kkday_orders.csv", import_dir / "existing.csv")
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "History Directory Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    before_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert before_resp.status_code == 200
    assert before_resp.json() == []

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "scheduled"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200

    after_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert after_resp.status_code == 200
    files = after_resp.json()
    assert len(files) == 1
    assert files[0]["file_name"] == "existing.csv"
    assert files[0]["import_method"] == "scheduled_scan"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_manual_sync_scan_is_labeled_in_import_file_history(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    shutil.copy2(sample_dir / "kkday_orders.csv", import_dir / "manual.csv")
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Manual Scan History Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    files = files_resp.json()
    assert len(files) == 1
    assert files[0]["file_name"] == "manual.csv"
    assert files[0]["import_method"] == "manual_scan"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_scheduled_scan_skips_same_name_same_fingerprint(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    shutil.copy2(sample_dir / "kkday_orders.csv", import_dir / "scheduled.csv")
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Scheduled Duplicate Skip Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    first_sync = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "scheduled"},
        headers=auth_headers,
    )
    second_sync = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "scheduled"},
        headers=auth_headers,
    )

    assert first_sync.status_code == 200
    assert second_sync.status_code == 200
    assert first_sync.json()["created_orders"] == 2
    assert second_sync.json()["created_orders"] == 0
    assert second_sync.json()["updated_orders"] == 0

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    files = files_resp.json()
    assert len(files) == 1
    assert files[0]["file_name"] == "scheduled.csv"
    assert files[0]["import_method"] == "scheduled_scan"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_run_file_endpoint_processes_only_selected_file(client: TestClient, auth_headers: dict[str, str], sample_dir: Path) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Single File Sync Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    source_bytes = (sample_dir / "kkday_orders.csv").read_bytes()

    first_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("kkday_orders.csv", source_bytes, "text/csv")},
        headers=auth_headers,
    )
    second_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={
            "file": (
                "kkday_orders.csv",
                source_bytes.replace(b"26KKTEST001", b"26KKTEST101").replace(b"26KKTEST002", b"26KKTEST102"),
                "text/csv",
            )
        },
        headers=auth_headers,
    )
    assert first_upload.status_code == 200
    assert second_upload.status_code == 200

    run_file_resp = client.post(
        "/api/sync-jobs/run-file",
        json={
            "platform_account_id": account_id,
            "file_name": first_upload.json()["file_name"],
            "trigger_mode": "manual",
        },
        headers=auth_headers,
    )
    assert run_file_resp.status_code == 200
    assert run_file_resp.json()["files_scanned"] == 1

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    files = {item["file_name"]: item for item in files_resp.json()}
    assert files[first_upload.json()["file_name"]]["processed"] is True
    assert files[second_upload.json()["file_name"]]["processed"] is False
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_run_file_endpoint_rejects_duplicate_uploaded_file(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Single File Duplicate Upload Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    source_bytes = (sample_dir / "kkday_orders.csv").read_bytes()

    first_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("kkday_orders.csv", source_bytes, "text/csv")},
        headers=auth_headers,
    )
    second_upload = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("kkday_orders.csv", source_bytes, "text/csv")},
        headers=auth_headers,
    )

    assert first_upload.status_code == 200
    assert second_upload.status_code == 400
    assert "已处理过" in second_upload.json()["detail"]
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_orders_endpoint_supports_server_side_filters(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
    rezio_sample_dir: Path,
) -> None:
    kkday_account_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "KKday Filter Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    kkday_account_id = kkday_account_resp.json()["id"]

    rezio_account_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Rezio Filter Account",
            "source_platform": "Rezio",
            "import_dir": str(rezio_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    rezio_account_id = rezio_account_resp.json()["id"]

    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": kkday_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": rezio_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )

    rezio_orders_resp = client.get("/api/orders", params={"source_platform": "Rezio"}, headers=auth_headers)
    assert rezio_orders_resp.status_code == 200
    rezio_orders = rezio_orders_resp.json()
    assert len(rezio_orders) == 1
    assert rezio_orders[0]["source_platform"] == "Rezio"

    keyword_resp = client.get(
        "/api/orders",
        params={"platform_account_id": kkday_account_id, "keyword": "26KKTEST001"},
        headers=auth_headers,
    )
    assert keyword_resp.status_code == 200
    keyword_orders = keyword_resp.json()
    assert len(keyword_orders) == 1
    assert keyword_orders[0]["platform_order_id"] == "26KKTEST001"

    booked_date_resp = client.get("/api/orders", params={"booked_date_from": "2026-04-02", "booked_date_to": "2026-04-02"}, headers=auth_headers)
    assert booked_date_resp.status_code == 200
    booked_date_orders = booked_date_resp.json()
    assert len(booked_date_orders) == 1
    assert booked_date_orders[0]["platform_order_id"] == "26KKTEST002"

    travel_date_resp = client.get("/api/orders", params={"travel_date_from": "2026-05-02"}, headers=auth_headers)
    assert travel_date_resp.status_code == 200
    travel_date_orders = travel_date_resp.json()
    assert len(travel_date_orders) == 1
    assert travel_date_orders[0]["platform_order_id"] == "26KKTEST002"

    rezio_status = rezio_orders[0]["status"]
    status_resp = client.get("/api/orders", params={"status": rezio_status}, headers=auth_headers)
    assert status_resp.status_code == 200
    status_orders = status_resp.json()
    assert len(status_orders) == 1
    assert status_orders[0]["platform_account_id"] == rezio_account_id


def test_order_stats_overview_returns_import_focused_metrics(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Stats Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )

    stats_resp = client.get(
        "/api/order-stats/overview",
        params={"days": 30, "platform_account_id": account_id},
        headers=auth_headers,
    )
    assert stats_resp.status_code == 200
    payload = stats_resp.json()
    assert len(payload["kpis"]) == 6
    assert len(payload["order_trend"]) == 30
    assert "recent_order_changes" in payload
    assert payload["recent_order_changes"]
    assert payload["recent_order_changes"][0]["change_type"] in {"created", "updated", "cancelled", "rescheduled"}


def test_order_stats_change_summary_shows_before_after_values_and_supports_date_range(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Change Summary Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    first_sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert first_sync_resp.status_code == 200

    sample_file = sample_dir / "kkday_orders.csv"
    updated_file = sample_dir / "kkday_orders_update.csv"
    updated_content = sample_file.read_text(encoding="utf-8-sig").replace("VIP", "VIP-UPDATED", 1)
    updated_file.write_text(updated_content, encoding="utf-8-sig")

    second_sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert second_sync_resp.status_code == 200
    assert second_sync_resp.json()["updated_orders"] >= 1

    stats_resp = client.get(
        "/api/order-stats/overview",
        params={
            "days": 30,
            "platform_account_id": account_id,
            "change_type": "updated",
            "booked_date_from": "2026-04-01",
            "booked_date_to": "2026-04-01",
        },
        headers=auth_headers,
    )
    assert stats_resp.status_code == 200
    payload = stats_resp.json()
    assert payload["recent_order_changes"]
    assert "备注:" in payload["recent_order_changes"][0]["change_summary"]
    assert "VIP-UPDATED" in payload["recent_order_changes"][0]["change_summary"]
    assert "->" in payload["recent_order_changes"][0]["change_summary"]
    total_orders_kpi = next(item for item in payload["kpis"] if item["label"] == "total_orders")
    changed_orders_kpi = next(item for item in payload["kpis"] if item["label"] == "changed_orders")
    assert total_orders_kpi["value"] == 1
    assert changed_orders_kpi["value"] == 1
    assert len(payload["order_trend"]) == 1

    future_resp = client.get(
        "/api/order-stats/overview",
        params={
            "days": 30,
            "platform_account_id": account_id,
            "change_type": "updated",
            "booked_date_from": "2099-01-01",
            "booked_date_to": "2099-01-31",
        },
        headers=auth_headers,
    )
    assert future_resp.status_code == 200
    future_payload = future_resp.json()
    assert future_payload["recent_order_changes"] == []
    changed_orders_kpi = next(item for item in future_payload["kpis"] if item["label"] == "changed_orders")
    assert changed_orders_kpi["value"] == 0


def test_orders_export_respects_current_filters(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Export Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )

    export_resp = client.get(
        "/api/orders/export",
        params={"platform_account_id": account_id, "keyword": "26KKTEST001"},
        headers=auth_headers,
    )

    assert export_resp.status_code == 200
    assert "text/csv" in export_resp.headers["content-type"]
    assert "26KKTEST001" in export_resp.text
    assert "26KKTEST002" not in export_resp.text
    assert "recent_order_changes" not in export_resp.text
    assert "change_summary" not in export_resp.text
    export_rows = list(csv.DictReader(StringIO(export_resp.text.lstrip("\ufeff"))))
    assert export_rows
    assert export_rows[0]["平台订单号"] == "26KKTEST001"
    assert "渠道订单号" in export_rows[0]
    assert "购物车ID" in export_rows[0]
    assert "旅客姓名列表" in export_rows[0]
    assert "航班列表" in export_rows[0]
    assert "更新时间" in export_rows[0]

    created_export_resp = client.get(
        "/api/orders/export",
        params={"platform_account_id": account_id, "change_type": "created"},
        headers=auth_headers,
    )
    assert created_export_resp.status_code == 200
    assert "26KKTEST001" in created_export_resp.text
    assert "created_at" not in created_export_resp.text
    assert "change_summary" not in created_export_resp.text

    xlsx_export_resp = client.get(
        "/api/orders/export",
        params={"platform_account_id": account_id, "keyword": "26KKTEST001", "export_format": "xlsx"},
        headers=auth_headers,
    )
    assert xlsx_export_resp.status_code == 200
    assert "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" in xlsx_export_resp.headers["content-type"]
    workbook = load_workbook(BytesIO(xlsx_export_resp.content), data_only=True)
    worksheet = workbook.active
    headers = [cell.value for cell in worksheet[1]]
    assert worksheet.title == "订单数据"
    assert headers[:5] == ["平台订单号", "供应商订单号", "渠道订单号", "购物车ID", "平台"]
    assert "旅客姓名列表" in headers
    assert worksheet["A2"].value == "26KKTEST001"

    visa_export_resp = client.get(
        "/api/orders/export",
        params={"platform_account_id": account_id, "fulfillment_service_type": "visa"},
        headers=auth_headers,
    )
    assert visa_export_resp.status_code == 200
    assert "26KKTEST001" in visa_export_resp.text
    assert "26KKTEST002" not in visa_export_resp.text

    fast_track_export_resp = client.get(
        "/api/orders/export",
        params={"platform_account_id": account_id, "fulfillment_service_type": "fast_track"},
        headers=auth_headers,
    )
    assert fast_track_export_resp.status_code == 200
    assert "26KKTEST001" not in fast_track_export_resp.text
    assert "26KKTEST002" in fast_track_export_resp.text

    fulfillment_all_resp = client.get(
        "/api/orders/fulfillment-export",
        params={"platform_account_id": account_id, "scope": "all"},
        headers=auth_headers,
    )
    assert fulfillment_all_resp.status_code == 200
    assert "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" in fulfillment_all_resp.headers["content-type"]
    fulfillment_all_workbook = load_workbook(BytesIO(fulfillment_all_resp.content), data_only=True)
    assert fulfillment_all_workbook.sheetnames == ["通关服务", "签证服务"]
    assert fulfillment_all_workbook["通关服务"]["A2"].value == "26KKTEST002"
    assert fulfillment_all_workbook["签证服务"]["A2"].value == "26KKTEST001"

    fulfillment_fast_track_resp = client.get(
        "/api/orders/fulfillment-export",
        params={"platform_account_id": account_id, "scope": "fast_track"},
        headers=auth_headers,
    )
    assert fulfillment_fast_track_resp.status_code == 200
    fast_track_workbook = load_workbook(BytesIO(fulfillment_fast_track_resp.content), data_only=True)
    assert fast_track_workbook.sheetnames == ["通关服务"]
    assert fast_track_workbook["通关服务"]["A2"].value == "26KKTEST002"

    fulfillment_visa_resp = client.get(
        "/api/orders/fulfillment-export",
        params={"platform_account_id": account_id, "scope": "visa"},
        headers=auth_headers,
    )
    assert fulfillment_visa_resp.status_code == 200
    visa_workbook = load_workbook(BytesIO(fulfillment_visa_resp.content), data_only=True)
    assert visa_workbook.sheetnames == ["签证服务"]
    assert visa_workbook["签证服务"]["A2"].value == "26KKTEST001"


def test_scheduled_email_tick_parses_matches_and_applies_common_order_change(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
    monkeypatch,
) -> None:
    from app.db import session as db_session
    from app.models.email_account import EmailAccount
    from app.models.email_message import EmailMessage
    from app.models.order import Order
    from app.services import email_sync_service

    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Email Change Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )

    with db_session.SessionLocal() as db:
        account = EmailAccount(
            email_address="ops@example.com",
            display_name="Ops",
            provider="custom",
            imap_host="imap.example.com",
            imap_port=993,
            imap_username="ops@example.com",
            imap_password_encrypted="placeholder",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="ops@example.com",
            smtp_password_encrypted="placeholder",
            sync_enabled=True,
            sync_interval_minutes=30,
        )
        db.add(account)
        db.flush()
        db.add(
            EmailMessage(
                email_account_id=account.id,
                message_id="change-001",
                from_address="notice@mail.kkday.com",
                from_name="KKday",
                to_addresses=["ops@example.com"],
                subject="KKday 訂單改期通知 訂單編號：26KKTEST001",
                body_text="訂單編號：26KKTEST001\n改期至：2026-05-03\n人數：4\n航班編號：BR123\n備註：客人已確認",
                received_at=datetime.utcnow(),
                source_platform="kkday",
                processing_status="pending",
            )
        )
        db.commit()

        monkeypatch.setattr(email_sync_service, "sync_emails_for_account", lambda *_args, **_kwargs: 0)
        tick_status = email_sync_service.scheduled_email_sync_tick(db)

        order = db.query(Order).filter(Order.platform_order_id == "26KKTEST001").first()
        assert tick_status == "success"
        assert order is not None
        assert order.travel_date.isoformat() == "2026-05-03"
        assert order.status == "rescheduled"
        assert order.pax == 4
        assert order.flight_number == "BR123"
        assert order.remarks == "客人已確認"


def test_scheduled_email_tick_returns_partial_failed_when_account_sync_fails(monkeypatch) -> None:
    from app.db import session as db_session
    from app.models.email_account import EmailAccount
    from app.services import email_sync_service

    with db_session.SessionLocal() as db:
        account = EmailAccount(
            email_address="ops@example.com",
            display_name="Ops",
            provider="custom",
            imap_host="imap.example.com",
            imap_port=993,
            imap_username="ops@example.com",
            imap_password_encrypted="placeholder",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="ops@example.com",
            smtp_password_encrypted="placeholder",
            sync_enabled=True,
            sync_interval_minutes=30,
        )
        db.add(account)
        db.commit()

        def raise_sync_failure(*args, **kwargs):
            raise RuntimeError("simulated email sync failure")

        monkeypatch.setattr(email_sync_service, "sync_emails_for_account", raise_sync_failure)

        assert email_sync_service.scheduled_email_sync_tick(db) == "partial_failed"


def test_order_timeline_unifies_order_changes_email_events_and_fulfillment(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Timeline Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]
    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    orders_resp = client.get("/api/orders", params={"platform_account_id": account_id}, headers=auth_headers)
    order_id = orders_resp.json()[0]["id"]

    timeline_resp = client.get(f"/api/orders/{order_id}/timeline", headers=auth_headers)

    assert timeline_resp.status_code == 200
    payload = timeline_resp.json()
    sources = {item["source"] for item in payload["items"]}
    assert "order_change" in sources
    assert "fulfillment" in sources


def test_upload_auto_preprocesses_alias_headers_into_importable_file(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "AI Preprocess Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={
            "file": (
                "alias-headers.csv",
                (
                    "order no,order status,departure date,booking date,product name,quantity\n"
                    "AI-001,Confirmed,2026-05-18,2026-04-18 10:20,Airport Transfer,2\n"
                ).encode("utf-8"),
                "text/csv",
            )
        },
        headers=auth_headers,
    )
    assert upload_resp.status_code == 200
    payload = upload_resp.json()
    assert payload["analysis_status"] == "importable"
    assert payload["transformed"] is True
    assert payload["normalized_file_name"]

    import_resp = client.post(
        "/api/sync-jobs/run-file",
        json={
            "platform_account_id": account_id,
            "file_name": payload["file_name"],
            "file_path": payload["file_path"],
            "trigger_mode": "manual",
        },
        headers=auth_headers,
    )
    assert import_resp.status_code == 200
    assert import_resp.json()["created_orders"] == 1

    orders_resp = client.get("/api/orders", params={"platform_account_id": account_id}, headers=auth_headers)
    orders = orders_resp.json()
    assert len(orders) == 1
    assert orders[0]["platform_order_id"] == "AI-001"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_upload_marks_unimportable_file_and_returns_reason(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Unimportable Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("broken.csv", b"foo,bar,baz\n1,2,3\n", "text/csv")},
        headers=auth_headers,
    )
    assert upload_resp.status_code == 200
    payload = upload_resp.json()
    assert payload["analysis_status"] == "unimportable"
    assert payload["analysis_summary"] == "无法导入"
    assert "预处理结果" in payload["analysis_detail"]

    files_resp = client.get(f"/api/platform-accounts/{account_id}/import-files", headers=auth_headers)
    assert files_resp.status_code == 200
    assert files_resp.json()[0]["analysis_status"] == "unimportable"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_ai_preprocess_settings_api_can_read_and_update(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    get_resp = client.get("/api/ai-preprocess-settings", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["provider"] == "openai"
    assert "order_enabled" in get_resp.json()
    assert "email_enabled" in get_resp.json()

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-4o", "display_name": "GPT-4o"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    update_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": False,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "gpt-4o",
            "api_key": "test-key",
            "base_url": "https://example.com/v1",
            "timeout_seconds": 120,
        },
        headers=auth_headers,
    )
    assert update_resp.status_code == 200
    payload = update_resp.json()
    assert payload["enabled"] is True
    assert payload["order_enabled"] is True
    assert payload["email_enabled"] is False
    assert payload["api_key"] == "test-key"
    assert payload["base_url"] == "https://example.com/v1"
    assert payload["timeout_seconds"] == 120
    assert payload["provider_configs"]["openai"]["api_key"] == "test-key"
    assert payload["provider_configs"]["openai"]["base_url"] == "https://example.com/v1"
    assert payload["provider_configs"]["openai"]["timeout_seconds"] == 120

    invalid_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": False,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "not-maintained",
            "api_key": "test-key",
            "timeout_seconds": 120,
        },
        headers=auth_headers,
    )
    assert invalid_resp.status_code == 400


def test_ai_preprocess_settings_keeps_provider_specific_runtime_values(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    openai_model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-4o", "display_name": "GPT-4o"},
        headers=auth_headers,
    )
    assert openai_model_resp.status_code == 200
    deepseek_model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "deepseek", "model_id": "deepseek-chat", "display_name": "DeepSeek Chat"},
        headers=auth_headers,
    )
    assert deepseek_model_resp.status_code == 200

    openai_settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "gpt-4o",
            "api_key": "openai-key",
            "base_url": "https://openai.example/v1",
            "timeout_seconds": 111,
        },
        headers=auth_headers,
    )
    assert openai_settings_resp.status_code == 200

    deepseek_settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": False,
            "email_enabled": True,
            "provider": "deepseek",
            "model": "deepseek-chat",
            "api_key": "deepseek-key",
            "base_url": "https://deepseek.example/v1",
            "timeout_seconds": 222,
        },
        headers=auth_headers,
    )
    assert deepseek_settings_resp.status_code == 200

    settings_resp = client.get("/api/ai-preprocess-settings", headers=auth_headers)
    assert settings_resp.status_code == 200
    provider_configs = settings_resp.json()["provider_configs"]
    assert provider_configs["openai"]["api_key"] == "openai-key"
    assert provider_configs["openai"]["base_url"] == "https://openai.example/v1"
    assert provider_configs["openai"]["timeout_seconds"] == 111
    assert provider_configs["deepseek"]["api_key"] == "deepseek-key"
    assert provider_configs["deepseek"]["base_url"] == "https://deepseek.example/v1"
    assert provider_configs["deepseek"]["timeout_seconds"] == 222


def test_ai_model_options_can_be_managed_from_api(client: TestClient, auth_headers: dict[str, str]) -> None:
    from app.db import session as db_session

    list_resp = client.get("/api/ai-model-options?include_disabled=true", headers=auth_headers)
    assert list_resp.status_code == 200
    assert list_resp.json() == []

    create_resp = client.post(
        "/api/ai-model-options",
        json={
            "provider": "deepseek",
            "model_id": "deepseek-new",
            "display_name": "DeepSeek New",
            "description": "New rolling model",
            "is_enabled": True,
            "sort_order": 0,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    created = create_resp.json()
    assert created["model_id"] == "deepseek-new"
    assert created["sort_order"] == 0

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": True,
            "provider": "deepseek",
            "model": "deepseek-new",
            "api_key": "db-model-key",
            "timeout_seconds": 300,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200
    with db_session.SessionLocal() as db:
        runtime_config = get_effective_ai_runtime_config(db)
        assert runtime_config.enabled is True
        assert runtime_config.order_enabled is True
        assert runtime_config.email_enabled is True

    update_resp = client.put(
        f"/api/ai-model-options/{created['id']}",
        json={"display_name": "DeepSeek New Stable", "is_enabled": False, "sort_order": 0},
        headers=auth_headers,
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["display_name"] == "DeepSeek New Stable"
    assert update_resp.json()["is_enabled"] is False
    assert update_resp.json()["sort_order"] == 0
    disabled_settings_resp = client.get("/api/ai-preprocess-settings", headers=auth_headers)
    assert disabled_settings_resp.status_code == 200
    disabled_settings = disabled_settings_resp.json()
    assert disabled_settings["enabled"] is False
    assert disabled_settings["order_enabled"] is False
    assert disabled_settings["email_enabled"] is False
    with db_session.SessionLocal() as db:
        runtime_config = get_effective_ai_runtime_config(db)
        assert runtime_config.enabled is False
        assert runtime_config.order_enabled is False
        assert runtime_config.email_enabled is False

    enabled_resp = client.get("/api/ai-model-options", headers=auth_headers)
    assert enabled_resp.status_code == 200
    assert all(item["model_id"] != "deepseek-new" for item in enabled_resp.json())

    reenable_resp = client.put(
        f"/api/ai-model-options/{created['id']}",
        json={"is_enabled": True},
        headers=auth_headers,
    )
    assert reenable_resp.status_code == 200
    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": True,
            "provider": "deepseek",
            "model": "deepseek-new",
            "api_key": "db-model-key",
            "timeout_seconds": 300,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    delete_resp = client.delete(f"/api/ai-model-options/{created['id']}", headers=auth_headers)
    assert delete_resp.status_code == 200

    after_delete_resp = client.get("/api/ai-model-options?include_disabled=true", headers=auth_headers)
    assert after_delete_resp.status_code == 200
    assert all(item["model_id"] != "deepseek-new" for item in after_delete_resp.json())
    deleted_settings_resp = client.get("/api/ai-preprocess-settings", headers=auth_headers)
    assert deleted_settings_resp.status_code == 200
    deleted_settings = deleted_settings_resp.json()
    assert deleted_settings["enabled"] is False
    assert deleted_settings["order_enabled"] is False
    assert deleted_settings["email_enabled"] is False
    with db_session.SessionLocal() as db:
        runtime_config = get_effective_ai_runtime_config(db)
        assert runtime_config.enabled is False
        assert runtime_config.order_enabled is False
        assert runtime_config.email_enabled is False


def test_ai_provider_base_urls_cover_common_vendors() -> None:
    assert resolve_ai_base_url("openai", None) == "https://api.openai.com/v1"
    assert resolve_ai_base_url("gemini", None) == "https://generativelanguage.googleapis.com/v1beta/openai/"
    assert resolve_ai_base_url("deepseek", None) == "https://api.deepseek.com"
    assert resolve_ai_base_url("glm", None) == "https://open.bigmodel.cn/api/paas/v4"
    assert resolve_ai_base_url("minimax", None) == "https://api.minimax.io/v1"
    assert resolve_ai_base_url("qwen", None) == "https://dashscope.aliyuncs.com/compatible-mode/v1"
    assert resolve_ai_base_url("deepseek", "https://custom.example/v1") == "https://custom.example/v1"


def test_ai_preprocess_decision_request_passes_usage_context_as_kwargs(monkeypatch) -> None:
    from app.services import import_preprocess_service
    from app.services.ai_preprocess_settings_service import AIImportRuntimeConfig

    captured_kwargs: dict[str, object] = {}

    def fake_ai_decision(platform, workbook_preview, runtime_config=None, validation_feedback=None, **kwargs):
        captured_kwargs.update(kwargs)
        return AIPreprocessDecision(status="importable", summary="", detail_message="", sheets=[])

    monkeypatch.setattr(import_preprocess_service, "get_ai_preprocess_decision", fake_ai_decision)

    runtime_config = AIImportRuntimeConfig(
        enabled=True,
        order_enabled=True,
        email_enabled=False,
        provider="openai",
        model="gpt-4o",
        api_key="fake-key",
        base_url=None,
        timeout_seconds=300,
        skill_path="backend/app/skills/import_preprocess_openai_skill.md",
        preview_rows=12,
        preview_columns=16,
    )

    import_preprocess_service.request_ai_preprocess_decision(
        platform="KKday",
        workbook_preview={"sheet1": {"preview_rows": []}},
        runtime_config=runtime_config,
        validation_feedback={"validation_error": "retry"},
        operation_id="usage-operation-kwargs",
        attempt=2,
        request_ref_type="import_file",
        request_ref_id="file-001",
    )

    assert captured_kwargs == {
        "operation_id": "usage-operation-kwargs",
        "attempt": 2,
        "request_ref_type": "import_file",
        "request_ref_id": "file-001",
    }


def test_ai_usage_records_and_summary_api(client: TestClient, auth_headers: dict[str, str]) -> None:
    record_ai_completion(
        lambda: FakeCompletion(prompt_tokens=100, completion_tokens=30, total_tokens=130),
        feature="order_import_preprocess",
        provider="openai",
        model="gpt-4o",
        operation_id="usage-order-001",
        attempt=1,
        request_ref_type="import_file",
        request_ref_id="file-001",
    )
    update_ai_usage_acceptance("usage-order-001", attempt=1, is_accepted=True, output_summary="accepted")

    try:
        record_ai_completion(
            lambda: (_ for _ in ()).throw(RuntimeError("provider timeout")),
            feature="email_parse",
            provider="openai",
            model="gpt-4o",
            operation_id="usage-email-001",
            attempt=1,
            request_ref_type="email_message",
            request_ref_id=7,
        )
    except RuntimeError:
        pass

    summary_resp = client.get("/api/ai-usage/summary", headers=auth_headers)
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["total_calls"] == 2
    assert summary["success_calls"] == 1
    assert summary["failed_calls"] == 1
    assert summary["accepted_calls"] == 1
    assert summary["prompt_tokens"] == 100
    assert summary["completion_tokens"] == 30
    assert summary["total_tokens"] == 130
    assert summary["usage_available_calls"] == 1
    assert {item["key"] for item in summary["by_feature"]} == {"email_parse", "order_import_preprocess"}
    assert summary["by_model"][0]["key"] == "openai/gpt-4o"
    assert summary["by_model"][0]["total_calls"] == 2
    assert summary["by_day"][0]["total_calls"] == 2
    assert summary["top_errors"][0]["error_type"] == "RuntimeError"

    order_summary_resp = client.get(
        "/api/ai-usage/summary",
        params={"feature": "order_import_preprocess"},
        headers=auth_headers,
    )
    assert order_summary_resp.status_code == 200
    order_summary = order_summary_resp.json()
    assert order_summary["total_calls"] == 1
    assert order_summary["accepted_calls"] == 1
    assert order_summary["total_tokens"] == 130

    records_resp = client.get("/api/ai-usage/records", headers=auth_headers)
    assert records_resp.status_code == 200
    records = records_resp.json()
    assert len(records) == 2
    assert records[0]["feature"] in {"email_parse", "order_import_preprocess"}
    assert any(record["request_ref_type"] == "email_message" and record["status"] == "failed" for record in records)


def test_ai_usage_marks_unparseable_model_output_as_not_accepted(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from app.services import ai_import_preprocess_service
    from app.services.ai_preprocess_settings_service import AIImportRuntimeConfig

    class FakeChatCompletions:
        def create(self, **kwargs):
            return FakeChatCompletion(content="not-json", prompt_tokens=40, completion_tokens=7)

    class FakeClient:
        def __init__(self, **kwargs) -> None:
            self.chat = type("Chat", (), {"completions": FakeChatCompletions()})()

    monkeypatch.setattr(ai_import_preprocess_service, "OpenAI", FakeClient)

    runtime_config = AIImportRuntimeConfig(
        enabled=True,
        order_enabled=True,
        email_enabled=False,
        provider="openai",
        model="gpt-usage-test",
        api_key="fake-key",
        base_url=None,
        timeout_seconds=300,
        skill_path=str(Path("backend/app/skills/import_preprocess_openai_skill.md").resolve()),
        preview_rows=12,
        preview_columns=16,
    )

    try:
        ai_import_preprocess_service.get_ai_preprocess_decision(
            "KKday",
            {"sheet1": {"preview_rows": [["header"]]}},
            runtime_config,
            operation_id="usage-unparseable-001",
            attempt=1,
        )
    except Exception:
        pass

    records_resp = client.get(
        "/api/ai-usage/records",
        params={"model": "gpt-usage-test"},
        headers=auth_headers,
    )
    assert records_resp.status_code == 200
    records = records_resp.json()
    assert len(records) == 1
    assert records[0]["status"] == "success"
    assert records[0]["is_accepted"] is False
    assert records[0]["prompt_tokens"] == 40
    assert records[0]["completion_tokens"] == 7
    assert records[0]["total_tokens"] == 47


def test_email_ai_fallback_uses_saved_ai_preprocess_settings(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from decimal import Decimal

    from app.db import session as db_session
    from app.models.email_account import EmailAccount
    from app.models.email_message import EmailMessage
    from app.services import email_parser_service
    from app.services.email_parser_service import ParsedEmailInfo

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-email-test", "display_name": "GPT Email Test"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": False,
            "email_enabled": True,
            "provider": "openai",
            "model": "gpt-email-test",
            "api_key": "db-email-key",
            "base_url": "https://ai.example.test/v1",
            "timeout_seconds": 123,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    captured: dict[str, object] = {}

    def fake_extract_order_info_by_ai(platform, subject, body, runtime_config):
        captured["platform"] = platform
        captured["subject"] = subject
        captured["body"] = body
        captured["enabled"] = runtime_config.enabled
        captured["order_enabled"] = runtime_config.order_enabled
        captured["email_enabled"] = runtime_config.email_enabled
        captured["provider"] = runtime_config.provider
        captured["model"] = runtime_config.model
        captured["api_key"] = runtime_config.api_key
        captured["base_url"] = runtime_config.base_url
        captured["timeout_seconds"] = runtime_config.timeout_seconds
        return ParsedEmailInfo(
            platform="kkday",
            order_id="AI-EMAIL-001",
            event_type="confirmation",
            changes={},
            confidence=Decimal("0.95"),
            summary="AI parsed by saved setting",
        )

    monkeypatch.setattr(email_parser_service, "extract_order_info_by_ai", fake_extract_order_info_by_ai)

    with db_session.SessionLocal() as db:
        account = EmailAccount(
            email_address="ai-fallback@example.com",
            display_name="AI Fallback",
            provider="custom",
            imap_host="imap.example.com",
            imap_port=993,
            imap_username="ai-fallback@example.com",
            imap_password_encrypted="placeholder",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="ai-fallback@example.com",
            smtp_password_encrypted="placeholder",
            sync_enabled=True,
            sync_interval_minutes=30,
        )
        db.add(account)
        db.flush()
        message = EmailMessage(
            email_account_id=account.id,
            message_id="ai-fallback-001",
            from_address="notice@example.com",
            from_name="Unknown Platform",
            to_addresses=["ai-fallback@example.com"],
            subject="Please review this travel platform message",
            body_text="This message has no rule-friendly order id and should use AI fallback.",
            received_at=datetime.utcnow(),
            source_platform=None,
            processing_status="pending",
        )
        db.add(message)
        db.commit()

        event = email_parser_service.parse_email_message(db, message.id)

        assert event is not None
        assert event.extracted_data["order_id"] == "AI-EMAIL-001"
        assert captured == {
            "platform": None,
            "subject": "Please review this travel platform message",
            "body": "This message has no rule-friendly order id and should use AI fallback.",
            "enabled": True,
            "order_enabled": False,
            "email_enabled": True,
            "provider": "openai",
            "model": "gpt-email-test",
            "api_key": "db-email-key",
            "base_url": "https://ai.example.test/v1",
            "timeout_seconds": 123,
        }


def test_email_ai_skill_takes_priority_when_enabled(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from decimal import Decimal

    from app.db import session as db_session
    from app.models.email_account import EmailAccount
    from app.models.email_message import EmailMessage
    from app.services import email_parser_service
    from app.services.email_parser_service import ParsedEmailInfo

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-email-priority-test", "display_name": "GPT Email Priority Test"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": False,
            "email_enabled": True,
            "provider": "openai",
            "model": "gpt-email-priority-test",
            "api_key": "db-email-key",
            "timeout_seconds": 123,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    called = False

    def fake_extract_order_info_by_ai(platform, subject, body, runtime_config):
        nonlocal called
        called = True
        return ParsedEmailInfo(
            platform="rezio",
            order_id="AI-PRIORITY-001",
            event_type="supplement",
            changes={"remarks": "AI skill parsed first"},
            confidence=Decimal("0.90"),
            summary="AI skill priority result",
        )

    monkeypatch.setattr(email_parser_service, "extract_order_info_by_ai", fake_extract_order_info_by_ai)

    with db_session.SessionLocal() as db:
        account = EmailAccount(
            email_address="ai-priority@example.com",
            display_name="AI Priority",
            provider="custom",
            imap_host="imap.example.com",
            imap_port=993,
            imap_username="ai-priority@example.com",
            imap_password_encrypted="placeholder",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="ai-priority@example.com",
            smtp_password_encrypted="placeholder",
            sync_enabled=True,
            sync_interval_minutes=30,
        )
        db.add(account)
        db.flush()
        message = EmailMessage(
            email_account_id=account.id,
            message_id="ai-priority-001",
            from_address="notice@example.com",
            from_name="Rezio",
            to_addresses=["ai-priority@example.com"],
            subject="Rezio 瑷傚柈淇敼閫氱煡",
            body_text="\n".join(
                [
                    "瑷傚柈绶ㄨ櫉锛歊ULE-ORDER-001",
                    "鏇存敼鏃ユ湡锛?026/06/18",
                    "浜烘暩锛?",
                ]
            ),
            received_at=datetime.utcnow(),
            source_platform="rezio",
            processing_status="pending",
        )
        db.add(message)
        db.commit()

        event = email_parser_service.parse_email_message(db, message.id)

        assert event is not None
        assert called is True
        assert event.extracted_data["order_id"] == "AI-PRIORITY-001"
        assert event.extracted_data["changes"] == {"remarks": "AI skill parsed first"}


def test_email_ai_fallback_respects_email_switch(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from app.db import session as db_session
    from app.models.email_account import EmailAccount
    from app.models.email_message import EmailMessage
    from app.services import email_parser_service

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-email-disabled-test", "display_name": "GPT Email Disabled Test"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "gpt-email-disabled-test",
            "api_key": "db-email-key",
            "timeout_seconds": 123,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    called = False

    def fake_extract_order_info_by_ai(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("邮件 AI 开关关闭时不应调用 AI 解析")

    monkeypatch.setattr(email_parser_service, "extract_order_info_by_ai", fake_extract_order_info_by_ai)

    with db_session.SessionLocal() as db:
        account = EmailAccount(
            email_address="ai-disabled@example.com",
            display_name="AI Disabled",
            provider="custom",
            imap_host="imap.example.com",
            imap_port=993,
            imap_username="ai-disabled@example.com",
            imap_password_encrypted="placeholder",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="ai-disabled@example.com",
            smtp_password_encrypted="placeholder",
            sync_enabled=True,
            sync_interval_minutes=30,
        )
        db.add(account)
        db.flush()
        message = EmailMessage(
            email_account_id=account.id,
            message_id="ai-disabled-001",
            from_address="notice@example.com",
            from_name="Unknown Platform",
            to_addresses=["ai-disabled@example.com"],
            subject="Please review this travel platform message",
            body_text="This message has no rule-friendly order id and should not use email AI.",
            received_at=datetime.utcnow(),
            source_platform=None,
            processing_status="pending",
        )
        db.add(message)
        db.commit()

        event = email_parser_service.parse_email_message(db, message.id)

        assert event is not None
        assert called is False


def test_rezio_email_rules_extract_order_change() -> None:
    from app.services.email_parser_service import extract_order_info_by_rules

    parsed = extract_order_info_by_rules(
        "rezio",
        "Rezio 訂單修改通知",
        "\n".join(
            [
                "訂單編號：RZ260318XM0155",
                "更改日期：2026/06/18",
                "人數：2",
                "航班編號：JL751",
            ]
        ),
    )

    assert parsed.platform == "rezio"
    assert parsed.order_id == "RZ260318XM0155"
    assert parsed.event_type == "order_change"
    assert parsed.changes["travel_date"] == "2026-06-18"
    assert parsed.changes["pax"] == 2
    assert parsed.changes["flight_number"] == "JL751"


def test_upload_can_use_ai_preprocess_when_switch_is_enabled(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from app.services import import_preprocess_service

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "AI Skill Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-4o", "display_name": "GPT-4o"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "gpt-4o",
            "api_key": "fake-key",
            "timeout_seconds": 300,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    def fake_ai_decision(platform, workbook_preview, runtime_config=None):
        assert platform == "KKday"
        assert "sheet1" in workbook_preview
        assert runtime_config is not None
        assert runtime_config.enabled is True
        assert runtime_config.order_enabled is True
        assert runtime_config.email_enabled is False
        return AIPreprocessDecision(
            status="importable",
            summary="AI 宸茶瘑鍒瓧娈靛苟鍙鍏?",
            detail_message="AI 鏍规嵁 skill 杩斿洖浜嗗瓧娈垫槧灏勩€?",
            sheets=[
                AISheetDecision(
                    sheet_name="sheet1",
                    template="kkday",
                    header_row_index=0,
                    column_mapping={
                        "serial_no": KKDAY_REQUIRED_COLUMNS[0],
                        "status_text": KKDAY_REQUIRED_COLUMNS[1],
                        "journey_day": KKDAY_REQUIRED_COLUMNS[2],
                        "ordered_at": KKDAY_REQUIRED_COLUMNS[3],
                        "item_title": KKDAY_REQUIRED_COLUMNS[4],
                        "total_people": KKDAY_REQUIRED_COLUMNS[5],
                    },
                )
            ],
        )

    monkeypatch.setattr(import_preprocess_service, "get_ai_preprocess_decision", fake_ai_decision)

    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={
            "file": (
                "ai-needed.csv",
                (
                    "serial_no,status_text,journey_day,ordered_at,item_title,total_people\n"
                    "AI-SKILL-001,Confirmed,2026-05-20,2026-04-18 12:30,Pickup Service,3\n"
                ).encode("utf-8"),
                "text/csv",
            )
        },
        headers=auth_headers,
    )
    assert upload_resp.status_code == 200
    payload = upload_resp.json()
    assert payload["analysis_status"] == "importable"
    assert payload["transformed"] is True
    assert payload["normalized_file_name"].endswith("__ai_normalized.xlsx")

    import_resp = client.post(
        "/api/sync-jobs/run-file",
        json={
            "platform_account_id": account_id,
            "file_name": payload["file_name"],
            "file_path": payload["file_path"],
            "trigger_mode": "manual",
        },
        headers=auth_headers,
    )
    assert import_resp.status_code == 200
    assert import_resp.json()["created_orders"] == 1

    orders_resp = client.get("/api/orders", params={"platform_account_id": account_id}, headers=auth_headers)
    orders = orders_resp.json()
    assert len(orders) == 1
    assert orders[0]["platform_order_id"] == "AI-SKILL-001"
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_upload_prefers_ai_skill_even_when_file_is_directly_importable(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from app.services import import_preprocess_service

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "AI Priority Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    account_id = create_resp.json()["id"]

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-order-priority-test", "display_name": "GPT Order Priority Test"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "gpt-order-priority-test",
            "api_key": "fake-key",
            "timeout_seconds": 300,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    called = False

    def fake_ai_decision(platform, workbook_preview, runtime_config=None):
        nonlocal called
        called = True
        assert platform == "KKday"
        assert "sheet1" in workbook_preview
        return AIPreprocessDecision(
            status="importable",
            summary="AI skill 优先解析订单文件",
            detail_message="AI skill 已先于规则完成字段映射。",
            sheets=[
                AISheetDecision(
                    sheet_name="sheet1",
                    template="kkday",
                    header_row_index=0,
                    column_mapping={column: column for column in KKDAY_REQUIRED_COLUMNS},
                )
            ],
        )

    monkeypatch.setattr(import_preprocess_service, "get_ai_preprocess_decision", fake_ai_decision)

    csv_content = (
        ",".join(KKDAY_REQUIRED_COLUMNS)
        + "\n"
        + "AI-FIRST-001,confirmed,2026-05-20,2026-04-18 12:30,Airport pickup,2\n"
    )
    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={
            "file": (
                "ai-first.csv",
                csv_content.encode("utf-8"),
                "text/csv",
            )
        },
        headers=auth_headers,
    )

    assert upload_resp.status_code == 200
    payload = upload_resp.json()
    assert called is True
    assert payload["analysis_status"] == "importable"
    assert payload["transformed"] is True
    assert payload["normalized_file_name"].endswith("__ai_normalized.xlsx")
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_ai_preprocess_preview_includes_workbook_profile(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from app.services import import_preprocess_service

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "AI Profile Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    account_id = create_resp.json()["id"]

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-profile-test", "display_name": "GPT Profile Test"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "gpt-profile-test",
            "api_key": "fake-key",
            "timeout_seconds": 300,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    def fake_ai_decision(platform, workbook_preview, runtime_config=None):
        sheet_profile = workbook_preview["sheet1"]
        assert sheet_profile["row_count"] == 4
        assert sheet_profile["column_count"] == 6
        assert sheet_profile["non_empty_range"]["first_row_index"] == 0
        assert sheet_profile["preview_rows"][0][0] == "文件说明"
        assert sheet_profile["candidate_header_rows"][0]["row_index"] == 1
        assert sheet_profile["candidate_header_rows"][0]["next_sample_rows"][0][0] == "AI-PROFILE-001"
        assert sheet_profile["tail_rows"]
        return AIPreprocessDecision(
            status="importable",
            summary="AI 使用文件画像识别表头",
            detail_message="AI 根据候选表头行完成映射。",
            sheets=[
                AISheetDecision(
                    sheet_name="sheet1",
                    template="kkday",
                    header_row_index=1,
                    confidence=0.96,
                    column_mapping={column: column for column in KKDAY_REQUIRED_COLUMNS},
                    field_evidence={
                        column: {"source_header": column, "column_index": index, "reason": "表头完全匹配"}
                        for index, column in enumerate(KKDAY_REQUIRED_COLUMNS)
                    },
                )
            ],
        )

    monkeypatch.setattr(import_preprocess_service, "get_ai_preprocess_decision", fake_ai_decision)

    csv_content = (
        "文件说明,,,,,\n"
        + ",".join(KKDAY_REQUIRED_COLUMNS)
        + "\n"
        + "AI-PROFILE-001,confirmed,2026-05-20,2026-04-18 12:30,Airport pickup,2\n"
        + "AI-PROFILE-002,confirmed,2026-05-21,2026-04-19 12:30,Airport pickup,3\n"
    )
    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("ai-profile.csv", csv_content.encode("utf-8"), "text/csv")},
        headers=auth_headers,
    )

    assert upload_resp.status_code == 200
    payload = upload_resp.json()
    assert payload["analysis_status"] == "importable"
    assert payload["transformed"] is True
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_ai_preprocess_retries_with_validation_feedback(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    from app.services import import_preprocess_service

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "AI Retry Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 200
    account_id = create_resp.json()["id"]

    model_resp = client.post(
        "/api/ai-model-options",
        json={"provider": "openai", "model_id": "gpt-retry-test", "display_name": "GPT Retry Test"},
        headers=auth_headers,
    )
    assert model_resp.status_code == 200

    settings_resp = client.put(
        "/api/ai-preprocess-settings",
        json={
            "enabled": True,
            "order_enabled": True,
            "email_enabled": False,
            "provider": "openai",
            "model": "gpt-retry-test",
            "api_key": "fake-key",
            "timeout_seconds": 300,
        },
        headers=auth_headers,
    )
    assert settings_resp.status_code == 200

    calls: list[dict | None] = []

    def fake_ai_decision(platform, workbook_preview, runtime_config=None, validation_feedback=None):
        calls.append(validation_feedback)
        if validation_feedback is None:
            return AIPreprocessDecision(
                status="importable",
                summary="AI 第一次映射",
                detail_message="第一次误用了不存在的表头。",
                sheets=[
                    AISheetDecision(
                        sheet_name="sheet1",
                        template="kkday",
                        header_row_index=0,
                        column_mapping={
                            **{column: column for column in KKDAY_REQUIRED_COLUMNS[:-1]},
                            "missing_people": KKDAY_REQUIRED_COLUMNS[-1],
                        },
                    )
                ],
            )
        assert "不存在的表头" in validation_feedback["validation_error"]
        return AIPreprocessDecision(
            status="importable",
            summary="AI 第二次修正映射",
            detail_message="AI 已根据系统反馈修正表头。",
            sheets=[
                AISheetDecision(
                    sheet_name="sheet1",
                    template="kkday",
                    header_row_index=0,
                    confidence=0.94,
                    column_mapping={column: column for column in KKDAY_REQUIRED_COLUMNS},
                    field_evidence={
                        column: {"source_header": column, "column_index": index, "reason": "表头完全匹配"}
                        for index, column in enumerate(KKDAY_REQUIRED_COLUMNS)
                    },
                )
            ],
        )

    monkeypatch.setattr(import_preprocess_service, "get_ai_preprocess_decision", fake_ai_decision)

    csv_content = (
        ",".join(KKDAY_REQUIRED_COLUMNS)
        + "\n"
        + "AI-RETRY-001,confirmed,2026-05-20,2026-04-18 12:30,Airport pickup,2\n"
    )
    upload_resp = client.post(
        f"/api/platform-accounts/{account_id}/upload-order-file",
        files={"file": ("ai-retry.csv", csv_content.encode("utf-8"), "text/csv")},
        headers=auth_headers,
    )

    assert upload_resp.status_code == 200
    payload = upload_resp.json()
    assert payload["analysis_status"] == "importable"
    assert payload["transformed"] is True
    assert len(calls) == 2
    assert calls[0] is None
    assert calls[1] is not None
    assert payload["normalized_file_name"].endswith("__ai_normalized.xlsx")
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_auth_flow_supports_me_logout_and_change_password(client: TestClient, auth_headers: dict[str, str]) -> None:
    me_resp = client.get("/api/auth/me", headers=auth_headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["username"] == "admin"
    assert "users.manage" in me_resp.json()["permissions"]

    change_resp = client.post(
        "/api/auth/change-password",
        json={"old_password": "admin123456", "new_password": "admin654321"},
        headers=auth_headers,
    )
    assert change_resp.status_code == 200

    old_login_resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123456"})
    assert old_login_resp.status_code == 401

    new_login_resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin654321"})
    assert new_login_resp.status_code == 200
    new_headers = {"Authorization": f"Bearer {new_login_resp.json()['token']}"}

    logout_resp = client.post("/api/auth/logout", headers=new_headers)
    assert logout_resp.status_code == 200

    me_after_logout_resp = client.get("/api/auth/me", headers=new_headers)
    assert me_after_logout_resp.status_code == 401


def test_auth_sessions_support_multiple_devices_and_single_session_revoke(client: TestClient) -> None:
    desktop_login = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123456"},
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0) Chrome/120.0"},
    )
    mobile_login = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123456"},
        headers={"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Safari/605.1"},
    )
    assert desktop_login.status_code == 200
    assert mobile_login.status_code == 200
    assert desktop_login.json()["token"] != mobile_login.json()["token"]

    desktop_headers = {"Authorization": f"Bearer {desktop_login.json()['token']}"}
    mobile_headers = {"Authorization": f"Bearer {mobile_login.json()['token']}"}
    sessions_resp = client.get("/api/auth/sessions", headers=desktop_headers)
    assert sessions_resp.status_code == 200
    sessions = sessions_resp.json()
    assert len(sessions) == 2
    assert sum(1 for item in sessions if item["is_current"]) == 1
    assert any("Windows" in item["device_label"] for item in sessions)
    assert any("iPhone" in item["device_label"] for item in sessions)

    mobile_session = next(item for item in sessions if "iPhone" in item["device_label"])
    revoke_resp = client.delete(f"/api/auth/sessions/{mobile_session['id']}", headers=desktop_headers)
    assert revoke_resp.status_code == 200

    desktop_me_resp = client.get("/api/auth/me", headers=desktop_headers)
    assert desktop_me_resp.status_code == 200

    mobile_me_resp = client.get("/api/auth/me", headers=mobile_headers)
    assert mobile_me_resp.status_code == 401


def test_auth_sessions_support_multiple_users_at_the_same_time(client: TestClient, auth_headers: dict[str, str]) -> None:
    create_user_resp = client.post(
        "/api/users",
        json={
            "username": "operator2",
            "full_name": "Second Operator",
            "role": "operator",
            "password": "operator234",
            "is_active": True,
            "assigned_platform_account_ids": [],
        },
        headers=auth_headers,
    )
    assert create_user_resp.status_code == 200

    admin_me_resp = client.get("/api/auth/me", headers=auth_headers)
    operator_headers = login_as(client, "operator2", "operator234")
    operator_me_resp = client.get("/api/auth/me", headers=operator_headers)
    assert admin_me_resp.status_code == 200
    assert operator_me_resp.status_code == 200
    assert admin_me_resp.json()["username"] == "admin"
    assert operator_me_resp.json()["username"] == "operator2"

    forbidden_users_resp = client.get("/api/users", headers=operator_headers)
    assert forbidden_users_resp.status_code == 403

    update_user_resp = client.put(
        f"/api/users/{create_user_resp.json()['id']}",
        json={
            "full_name": "Second Operator",
            "role": "operator",
            "password": None,
            "is_active": False,
            "assigned_platform_account_ids": [],
        },
        headers=auth_headers,
    )
    assert update_user_resp.status_code == 200

    operator_after_disable_resp = client.get("/api/auth/me", headers=operator_headers)
    assert operator_after_disable_resp.status_code == 401


def test_operator_permissions_allow_operational_work_but_block_admin_management(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    create_account_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Operator Scope Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_account_resp.json()["id"]
    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200

    create_user_resp = client.post(
        "/api/users",
        json={
            "username": "operator1",
            "full_name": "Operator User",
            "role": "operator",
            "password": "operator123",
            "is_active": True,
            "assigned_platform_account_ids": [],
        },
        headers=auth_headers,
    )
    assert create_user_resp.status_code == 200

    operator_headers = login_as(client, "operator1", "operator123")
    me_resp = client.get("/api/auth/me", headers=operator_headers)
    assert me_resp.status_code == 200
    payload = me_resp.json()
    assert payload["role"] == "operator"
    assert "email.manage" in payload["permissions"]
    assert "platform_accounts.manage" not in payload["permissions"]

    orders_resp = client.get("/api/orders", headers=operator_headers)
    assert orders_resp.status_code == 200
    assert len(orders_resp.json()) == 2

    stats_resp = client.get("/api/order-stats/overview", headers=operator_headers)
    assert stats_resp.status_code == 200

    email_resp = client.get("/api/email-accounts", headers=operator_headers)
    assert email_resp.status_code == 200

    forbidden_account_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Forbidden",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=operator_headers,
    )
    assert forbidden_account_resp.status_code == 403

    forbidden_users_resp = client.get("/api/users", headers=operator_headers)
    assert forbidden_users_resp.status_code == 403


def test_vendor_permissions_are_scoped_to_assigned_platform_accounts(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
    rezio_sample_dir: Path,
) -> None:
    kkday_account_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Vendor KKday Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    kkday_account_id = kkday_account_resp.json()["id"]
    rezio_account_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Vendor Rezio Account",
            "source_platform": "Rezio",
            "import_dir": str(rezio_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    rezio_account_id = rezio_account_resp.json()["id"]

    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": kkday_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": rezio_account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )

    create_user_resp = client.post(
        "/api/users",
        json={
            "username": "vendor1",
            "full_name": "Vendor User",
            "role": "vendor",
            "password": "vendor123",
            "is_active": True,
            "assigned_platform_account_ids": [kkday_account_id],
        },
        headers=auth_headers,
    )
    assert create_user_resp.status_code == 200

    vendor_headers = login_as(client, "vendor1", "vendor123")
    me_resp = client.get("/api/auth/me", headers=vendor_headers)
    assert me_resp.status_code == 200
    payload = me_resp.json()
    assert payload["role"] == "vendor"
    assert payload["assigned_platform_account_ids"] == [kkday_account_id]
    assert "orders.view" in payload["permissions"]
    assert "stats.view" not in payload["permissions"]

    accounts_resp = client.get("/api/platform-accounts", headers=vendor_headers)
    assert accounts_resp.status_code == 200
    accounts = accounts_resp.json()
    assert len(accounts) == 1
    assert accounts[0]["id"] == kkday_account_id

    dashboard_resp = client.get("/api/dashboard", headers=vendor_headers)
    assert dashboard_resp.status_code == 200
    assert dashboard_resp.json()["order_count"] == 2

    orders_resp = client.get("/api/orders", headers=vendor_headers)
    assert orders_resp.status_code == 200
    orders = orders_resp.json()
    assert len(orders) == 2
    assert all(item["platform_account_id"] == kkday_account_id for item in orders)

    forbidden_scope_resp = client.get(
        "/api/orders",
        params={"platform_account_id": rezio_account_id},
        headers=vendor_headers,
    )
    assert forbidden_scope_resp.status_code == 403

    stats_resp = client.get("/api/order-stats/overview", headers=vendor_headers)
    assert stats_resp.status_code == 403

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": kkday_account_id, "trigger_mode": "manual"},
        headers=vendor_headers,
    )
    assert sync_resp.status_code == 403


def test_request_id_header_is_returned(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers["X-Request-ID"]


def test_login_preflight_allows_localhost_and_loopback_dev_origins(client: TestClient) -> None:
    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": "http://127.0.0.1:6322",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:6322"


def test_upload_failure_returns_request_id_and_writes_runtime_log(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch,
    caplog,
) -> None:
    from app.api import routes
    from app import main as app_main

    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    import_dir = tmp_dir / "imports"
    import_dir.mkdir()
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Exploding Upload Account",
            "source_platform": "KKday",
            "import_dir": str(import_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    def raise_upload_error(*args, **kwargs):
        raise RuntimeError("simulated upload failure")

    monkeypatch.setattr(routes, "save_uploaded_import_file", raise_upload_error)

    with caplog.at_level(logging.ERROR):
        with TestClient(app_main.app, raise_server_exceptions=False) as error_client:
            response = error_client.post(
                f"/api/platform-accounts/{account_id}/upload-order-file",
                files={"file": ("broken.csv", b"broken", "text/csv")},
                headers=auth_headers,
            )

    assert response.status_code == 500
    assert response.headers["X-Request-ID"]
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
    assert "upload.failed" in caplog.text
    assert "request.failed" in caplog.text
    assert "unhandled_exception" in caplog.text
    assert any(
        record.getMessage() in {"request.failed", "unhandled_exception"}
        and getattr(record, "request_id", None) == response.headers["X-Request-ID"]
        for record in caplog.records
    )
    shutil.rmtree(tmp_dir, ignore_errors=True)


def test_metrics_endpoint_exposes_http_observability(client: TestClient) -> None:
    health_response = client.get("/health")
    assert health_response.status_code == 200

    metrics_response = client.get("/metrics")
    assert metrics_response.status_code == 200
    assert "text/plain" in metrics_response.headers["content-type"]
    assert "travel_order_http_requests_total" in metrics_response.text
    assert 'path="/health"' in metrics_response.text
    assert "travel_order_http_request_duration_seconds_bucket" in metrics_response.text


def test_scheduler_tick_logs_job_run_id(isolated_database: None, caplog) -> None:
    from app.services import scheduler

    with caplog.at_level(logging.INFO):
        scheduler.scheduled_sync_tick()

    assert "scheduler.tick.started" in caplog.text
    assert "scheduler.tick.completed" in caplog.text
    assert any(
        getattr(record, "job_run_id", "").startswith("scheduled_sync_tick-")
        for record in caplog.records
        if record.getMessage().startswith("scheduler.tick")
    )


def test_scheduler_tick_records_failed_status_when_tick_crashes(monkeypatch) -> None:
    from app.services import scheduler

    recorded: list[tuple[str, str]] = []

    def raise_due_accounts(*args, **kwargs):
        raise RuntimeError("simulated scheduler failure")

    monkeypatch.setattr(scheduler, "due_accounts", raise_due_accounts)
    monkeypatch.setattr(scheduler, "record_scheduler_job", lambda job_name, status: recorded.append((job_name, status)))

    try:
        scheduler.scheduled_sync_tick()
    except RuntimeError:
        pass

    assert recorded == [("scheduled_sync_tick", "failed")]


def test_scheduler_email_tick_records_partial_failed_status(monkeypatch) -> None:
    from app.core.config import settings
    from app.services import email_sync_service, scheduler

    recorded: list[tuple[str, str]] = []
    original_key = settings.email_encryption_key
    settings.email_encryption_key = "test-key"
    monkeypatch.setattr(email_sync_service, "scheduled_email_sync_tick", lambda *_args, **_kwargs: "partial_failed")
    monkeypatch.setattr(scheduler, "record_scheduler_job", lambda job_name, status: recorded.append((job_name, status)))

    try:
        scheduler.scheduled_email_sync_tick()
    finally:
        settings.email_encryption_key = original_key

    assert recorded == [("scheduled_email_sync_tick", "partial_failed")]


def test_kkday_sync_persists_p0_order_fields_and_default_traveler(
    client: TestClient,
    auth_headers: dict[str, str],
    sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "KKday P0 Account",
            "source_platform": "KKday",
            "import_dir": str(sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200

    orders_resp = client.get("/api/orders", params={"platform_account_id": account_id}, headers=auth_headers)
    assert orders_resp.status_code == 200
    first_order = next(item for item in orders_resp.json() if item["platform_order_id"] == "26KKTEST001")
    assert first_order["package_name"]
    assert first_order["quantity"] == 2
    assert first_order["adult_count"] == 2
    assert first_order["child_count"] == 0
    assert first_order["customer_nationality"] == "TW"
    assert first_order["service_type"] == "visa"
    assert first_order["visa_option"]
    assert first_order["source_file_name"] == "kkday_orders.csv"
    assert first_order["source_batch_id"] is not None
    assert len(first_order["travelers"]) == 1
    assert first_order["travelers"][0]["full_name"] == "王小明"
    assert first_order["fulfillment"]["service_type"] == "visa"


def test_klook_sync_persists_structured_flight_and_contact_fields(
    client: TestClient,
    auth_headers: dict[str, str],
    klook_sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Klook P0 Account",
            "source_platform": "Klook",
            "import_dir": str(klook_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200
    assert sync_resp.json()["created_orders"] == 1

    orders_resp = client.get("/api/orders", params={"platform_account_id": account_id}, headers=auth_headers)
    order = orders_resp.json()[0]
    assert order["platform_order_id"] == "BXT207093"
    assert order["package_name"]
    assert order["service_type"] == "fast_track"
    assert order["service_direction"] == "arrival"
    assert order["airport_code"] == "HAN"
    assert order["flight_number"] == "JL751"
    assert order["arrival_date"] == "2026-05-10"
    assert order["arrival_time"] == "21:50"
    assert order["contact_value"] == "YYY"
    assert len(order["travelers"]) == 1
    assert order["travelers"][0]["nationality"] == "日本"
    assert len(order["flights"]) >= 1
    assert order["flights"][0]["segment_type"] == "arrival"


def test_rezio_sync_persists_travelers_flights_and_fulfillment_fields(
    client: TestClient,
    auth_headers: dict[str, str],
    rezio_sample_dir: Path,
) -> None:
    create_resp = client.post(
        "/api/platform-accounts",
        json={
            "name": "Rezio P0 Account",
            "source_platform": "Rezio",
            "import_dir": str(rezio_sample_dir),
            "sync_interval_minutes": 60,
        },
        headers=auth_headers,
    )
    account_id = create_resp.json()["id"]

    sync_resp = client.post(
        "/api/sync-jobs/run",
        json={"platform_account_id": account_id, "trigger_mode": "manual"},
        headers=auth_headers,
    )
    assert sync_resp.status_code == 200

    orders_resp = client.get("/api/orders", params={"platform_account_id": account_id}, headers=auth_headers)
    order = orders_resp.json()[0]
    assert order["platform_order_id"] == "RZ260318XM0155"
    assert order["package_name"]
    assert order["service_type"] == "fast_track"
    assert order["service_direction"] == "arrival"
    assert order["airport_code"] == "PQC"
    assert order["arrival_date"] == "2026-02-21"
    assert order["departure_date"] == "2026-01-31"
    assert len(order["travelers"]) == 2
    assert order["travelers"][0]["passport_name"] == "LUO MING"
    assert len(order["flights"]) == 2
    assert {item["segment_type"] for item in order["flights"]} == {"arrival", "departure"}
    assert order["fulfillment"]["status"] == order["status"]


def test_schema_compatibility_upgrade_adds_new_order_columns() -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    db_path = tmp_dir / "compatibility.db"
    engine = create_engine(f"sqlite:///{db_path}", future=True)

    try:
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE orders (
                        id INTEGER PRIMARY KEY,
                        platform_account_id INTEGER NOT NULL,
                        source_platform VARCHAR(32) NOT NULL,
                        platform_order_id VARCHAR(100) NOT NULL,
                        supplier_order_id VARCHAR(100),
                        customer_name VARCHAR(100),
                        phone VARCHAR(50),
                        email VARCHAR(255),
                        product_name VARCHAR(255),
                        product_code VARCHAR(100),
                        travel_date DATE,
                        pax INTEGER,
                        amount NUMERIC(12, 2),
                        currency VARCHAR(16),
                        status VARCHAR(32),
                        booked_at DATETIME,
                        remarks TEXT,
                        raw_payload JSON,
                        created_at DATETIME,
                        updated_at DATETIME
                    )
                    """
                )
            )

        ensure_compatible_schema(engine)
        columns = {item["name"] for item in inspect(engine).get_columns("orders")}
        assert "package_name" in columns
        assert "customer_nationality" in columns
        assert "arrival_date" in columns
        assert "visa_option" in columns
        assert "source_batch_id" in columns
    finally:
        engine.dispose()
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_schema_compatibility_updates_import_batch_unique_key_to_include_fingerprint() -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    db_path = tmp_dir / "import-batch-key-compatibility.db"
    engine = create_engine(f"sqlite:///{db_path}", future=True)

    try:
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE platform_accounts (
                        id INTEGER NOT NULL PRIMARY KEY,
                        name VARCHAR(120) NOT NULL,
                        source_platform VARCHAR(32) NOT NULL,
                        import_dir TEXT NOT NULL,
                        is_active BOOLEAN NOT NULL,
                        sync_interval_minutes INTEGER NOT NULL,
                        last_synced_at DATETIME
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    CREATE TABLE import_batches (
                        id INTEGER NOT NULL PRIMARY KEY,
                        platform_account_id INTEGER NOT NULL,
                        file_name VARCHAR(255) NOT NULL,
                        file_path TEXT NOT NULL,
                        file_fingerprint VARCHAR(64) NOT NULL,
                        status VARCHAR(32) NOT NULL,
                        success_count INTEGER NOT NULL,
                        update_count INTEGER NOT NULL,
                        exception_count INTEGER NOT NULL,
                        raw_count INTEGER NOT NULL,
                        error_message TEXT,
                        created_at DATETIME NOT NULL,
                        processed_at DATETIME,
                        FOREIGN KEY(platform_account_id) REFERENCES platform_accounts (id),
                        CONSTRAINT uq_import_batch_account_file_path UNIQUE (platform_account_id, file_path)
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO platform_accounts (
                        id,
                        name,
                        source_platform,
                        import_dir,
                        is_active,
                        sync_interval_minutes
                    )
                    VALUES (1, 'Legacy Account', 'KKday', 'imports', 1, 60)
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO import_batches (
                        id,
                        platform_account_id,
                        file_name,
                        file_path,
                        file_fingerprint,
                        status,
                        success_count,
                        update_count,
                        exception_count,
                        raw_count,
                        created_at
                    )
                    VALUES (1, 1, 'fixed.csv', 'imports/fixed.csv', 'a' || substr(hex(randomblob(32)), 2), 'completed', 1, 0, 0, 1, CURRENT_TIMESTAMP)
                    """
                )
            )

        ensure_compatible_schema(engine)

        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO import_batches (
                        id,
                        platform_account_id,
                        file_name,
                        file_path,
                        file_fingerprint,
                        status,
                        success_count,
                        update_count,
                        exception_count,
                        raw_count,
                        created_at
                    )
                    VALUES (2, 1, 'fixed.csv', 'imports/fixed.csv', 'b' || substr(hex(randomblob(32)), 2), 'completed', 1, 0, 0, 1, CURRENT_TIMESTAMP)
                    """
                )
            )
            indexes = conn.execute(text("PRAGMA index_list('import_batches')")).mappings().all()
            unique_index_columns = []
            for index_row in indexes:
                if index_row["unique"] != 1:
                    continue
                unique_index_columns.append(
                    [
                        column["name"]
                        for column in conn.execute(text(f"PRAGMA index_info('{index_row['name']}')")).mappings().all()
                    ]
                )
        assert ["platform_account_id", "file_path", "file_fingerprint"] in unique_index_columns
    finally:
        engine.dispose()
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_postgresql_schema_compatibility_drops_legacy_import_batch_path_key() -> None:
    from app.db.schema import _drop_legacy_import_batch_path_key

    class CapturingConnection:
        def __init__(self) -> None:
            self.statements: list[str] = []

        def execute(self, statement) -> None:
            self.statements.append(str(statement))

    conn = CapturingConnection()

    _drop_legacy_import_batch_path_key(conn, "postgresql")

    assert conn.statements == [
        "ALTER TABLE import_batches DROP CONSTRAINT IF EXISTS uq_import_batch_account_file_path",
        "DROP INDEX IF EXISTS uq_import_batch_account_file_path",
    ]


def test_schema_compatibility_adds_original_file_name_to_import_file_analyses() -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    db_path = tmp_dir / "import-file-analysis-compatibility.db"
    engine = create_engine(f"sqlite:///{db_path}", future=True)

    try:
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE import_file_analyses (
                        id INTEGER NOT NULL PRIMARY KEY,
                        platform_account_id INTEGER NOT NULL,
                        file_name VARCHAR(255) NOT NULL,
                        file_path TEXT NOT NULL,
                        file_fingerprint VARCHAR(64) NOT NULL,
                        analysis_status VARCHAR(32) NOT NULL,
                        import_method VARCHAR(32),
                        summary TEXT NOT NULL,
                        detail_message TEXT,
                        normalized_file_path TEXT,
                        transformed BOOLEAN NOT NULL,
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO import_file_analyses (
                        id,
                        platform_account_id,
                        file_name,
                        file_path,
                        file_fingerprint,
                        analysis_status,
                        summary,
                        transformed,
                        created_at,
                        updated_at
                    )
                    VALUES (
                        1,
                        1,
                        'same-20260510093800976066.csv',
                        'imports/same-20260510093800976066.csv',
                        'abc',
                        'unimportable',
                        '',
                        0,
                        CURRENT_TIMESTAMP,
                        CURRENT_TIMESTAMP
                    )
                    """
                )
            )

        ensure_compatible_schema(engine)

        columns = {item["name"] for item in inspect(engine).get_columns("import_file_analyses")}
        with engine.begin() as conn:
            original_name = conn.execute(
                text("SELECT original_file_name FROM import_file_analyses WHERE id = 1")
            ).scalar_one()
        assert "original_file_name" in columns
        assert original_name == "same-20260510093800976066.csv"
    finally:
        engine.dispose()
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_schema_compatibility_upgrade_adds_session_device_columns() -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    db_path = tmp_dir / "session-compatibility.db"
    engine = create_engine(f"sqlite:///{db_path}", future=True)

    try:
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE user_sessions (
                        id INTEGER PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        token_hash VARCHAR(64) NOT NULL,
                        expires_at DATETIME NOT NULL,
                        created_at DATETIME NOT NULL,
                        last_used_at DATETIME NOT NULL
                    )
                    """
                )
            )

        ensure_compatible_schema(engine)
        columns = {item["name"] for item in inspect(engine).get_columns("user_sessions")}
        assert "device_label" in columns
        assert "user_agent" in columns
        assert "ip_address" in columns
    finally:
        engine.dispose()
        shutil.rmtree(tmp_dir, ignore_errors=True)


def test_schema_compatibility_creates_ai_provider_configs_from_current_setting() -> None:
    tmp_dir = Path(tempfile.mkdtemp(dir=Path.cwd()))
    db_path = tmp_dir / "ai-provider-config-compatibility.db"
    engine = create_engine(f"sqlite:///{db_path}", future=True)

    try:
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE ai_preprocess_settings (
                        id INTEGER NOT NULL PRIMARY KEY,
                        enabled BOOLEAN NOT NULL,
                        provider VARCHAR(32) NOT NULL,
                        model VARCHAR(64) NOT NULL,
                        api_key TEXT,
                        base_url TEXT,
                        timeout_seconds INTEGER NOT NULL,
                        skill_path TEXT NOT NULL,
                        created_at DATETIME,
                        updated_at DATETIME
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO ai_preprocess_settings (
                        id,
                        enabled,
                        provider,
                        model,
                        api_key,
                        base_url,
                        timeout_seconds,
                        skill_path,
                        created_at,
                        updated_at
                    )
                    VALUES (
                        1,
                        1,
                        'DeepSeek',
                        'deepseek-chat',
                        'legacy-key',
                        'https://legacy.example/v1',
                        234,
                        'memory/skill.md',
                        CURRENT_TIMESTAMP,
                        CURRENT_TIMESTAMP
                    )
                    """
                )
            )

        ensure_compatible_schema(engine)

        columns = {item["name"] for item in inspect(engine).get_columns("ai_preprocess_settings")}
        with engine.begin() as conn:
            provider_config = conn.execute(
                text(
                    """
                    SELECT provider, api_key, base_url, timeout_seconds
                    FROM ai_provider_configs
                    WHERE provider = 'deepseek'
                    """
                )
            ).mappings().one()
        assert "order_enabled" in columns
        assert "email_enabled" in columns
        assert provider_config["api_key"] == "legacy-key"
        assert provider_config["base_url"] == "https://legacy.example/v1"
        assert provider_config["timeout_seconds"] == 234
    finally:
        engine.dispose()
        shutil.rmtree(tmp_dir, ignore_errors=True)

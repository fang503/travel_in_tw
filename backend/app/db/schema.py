from sqlalchemy import Boolean, Column, Date, DateTime, Integer, JSON, MetaData, String, Table, Text, UniqueConstraint, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.schema import CreateColumn


ORDER_COMPAT_COLUMNS = [
    Column("channel_order_id", String(100), nullable=True),
    Column("cart_id", String(100), nullable=True),
    Column("customer_nationality", String(64), nullable=True),
    Column("package_name", String(255), nullable=True),
    Column("spec_1", String(255), nullable=True),
    Column("spec_2", String(255), nullable=True),
    Column("spec_3", String(255), nullable=True),
    Column("quantity", Integer, nullable=True),
    Column("adult_count", Integer, nullable=True),
    Column("child_count", Integer, nullable=True),
    Column("unit", String(64), nullable=True),
    Column("service_type", String(64), nullable=True),
    Column("service_direction", String(32), nullable=True),
    Column("airport_code", String(16), nullable=True),
    Column("airport_name", String(255), nullable=True),
    Column("flight_number", String(64), nullable=True),
    Column("arrival_date", Date, nullable=True),
    Column("arrival_time", String(16), nullable=True),
    Column("departure_date", Date, nullable=True),
    Column("departure_time", String(16), nullable=True),
    Column("contact_channel", String(64), nullable=True),
    Column("contact_value", String(255), nullable=True),
    Column("fulfillment_status", String(64), nullable=True),
    Column("visa_option", String(255), nullable=True),
    Column("visa_valid_from", Date, nullable=True),
    Column("visa_submission_date", Date, nullable=True),
    Column("visa_issuance_date", Date, nullable=True),
    Column("source_file_name", String(255), nullable=True),
    Column("source_batch_id", Integer, nullable=True),
]

EMAIL_OUTBOX_COMPAT_COLUMNS = [
    Column("external_message_id", String(512), nullable=True),
]

USER_COMPAT_COLUMNS = [
    Column("is_active", Boolean, nullable=True),
    Column("last_login_at", DateTime, nullable=True),
    Column("last_password_changed_at", DateTime, nullable=True),
]

USER_SESSION_COMPAT_COLUMNS = [
    Column("device_label", String(120), nullable=True),
    Column("user_agent", String(512), nullable=True),
    Column("ip_address", String(64), nullable=True),
]

IMPORT_EXCEPTION_COMPAT_COLUMNS = [
    Column("resolution_note", Text, nullable=True),
    Column("resolved_by", String(64), nullable=True),
    Column("resolved_at", DateTime, nullable=True),
]

IMPORT_FILE_ANALYSIS_COMPAT_COLUMNS = [
    Column("import_method", String(32), nullable=True),
    Column("original_file_name", String(255), nullable=True),
]

AI_PREPROCESS_SETTING_COMPAT_COLUMNS = [
    Column("order_enabled", Boolean, nullable=True),
    Column("email_enabled", Boolean, nullable=True),
]

AI_PROVIDER_CONFIGS_TABLE = Table(
    "ai_provider_configs",
    MetaData(),
    Column("id", Integer, primary_key=True),
    Column("provider", String(32), nullable=False, index=True),
    Column("api_key", Text, nullable=True),
    Column("base_url", Text, nullable=True),
    Column("timeout_seconds", Integer, nullable=False, default=300),
    Column("created_at", DateTime, nullable=True),
    Column("updated_at", DateTime, nullable=True),
    UniqueConstraint("provider", name="uq_ai_provider_configs_provider"),
)

AI_USAGE_RECORDS_TABLE = Table(
    "ai_usage_records",
    MetaData(),
    Column("id", Integer, primary_key=True),
    Column("feature", String(64), nullable=False, index=True),
    Column("operation_id", String(64), nullable=False, index=True),
    Column("attempt", Integer, nullable=False, default=1),
    Column("provider", String(32), nullable=False, index=True),
    Column("model", String(128), nullable=False, index=True),
    Column("status", String(16), nullable=False, index=True),
    Column("is_accepted", Boolean, nullable=True),
    Column("usage_available", Boolean, nullable=False, default=False),
    Column("prompt_tokens", Integer, nullable=True),
    Column("completion_tokens", Integer, nullable=True),
    Column("total_tokens", Integer, nullable=True),
    Column("latency_ms", Integer, nullable=True),
    Column("error_type", String(128), nullable=True),
    Column("error_message", Text, nullable=True),
    Column("request_ref_type", String(64), nullable=True),
    Column("request_ref_id", String(128), nullable=True),
    Column("input_summary", Text, nullable=True),
    Column("output_summary", Text, nullable=True),
    Column("metadata_json", JSON, nullable=True),
    Column("created_at", DateTime, nullable=True, index=True),
)

LEGACY_IMPORT_BATCH_PATH_KEY_NAME = "uq_import_batch_account_file_path"
IMPORT_BATCH_FINGERPRINT_KEY_NAME = "uq_import_batch_account_file_path_fingerprint"


def _drop_legacy_import_batch_path_key(conn, dialect_name: str) -> None:
    if dialect_name != "postgresql":
        return
    conn.execute(text(f"ALTER TABLE import_batches DROP CONSTRAINT IF EXISTS {LEGACY_IMPORT_BATCH_PATH_KEY_NAME}"))
    conn.execute(text(f"DROP INDEX IF EXISTS {LEGACY_IMPORT_BATCH_PATH_KEY_NAME}"))


def _sqlite_rebuild_import_batches_for_fingerprint_key(engine: Engine) -> None:
    with engine.begin() as conn:
        rows = conn.execute(text("PRAGMA index_list('import_batches')")).mappings().all()
        has_legacy_unique_key = False
        for row in rows:
            index_name = row["name"]
            if row["unique"] != 1:
                continue
            columns = [
                column["name"]
                for column in conn.execute(text(f"PRAGMA index_info('{index_name}')")).mappings().all()
            ]
            if columns == ["platform_account_id", "file_path"]:
                has_legacy_unique_key = True
                break

        if not has_legacy_unique_key:
            conn.execute(text(f"DROP INDEX IF EXISTS {LEGACY_IMPORT_BATCH_PATH_KEY_NAME}"))
            return

        conn.execute(text("PRAGMA foreign_keys=OFF"))
        conn.execute(text("PRAGMA legacy_alter_table=ON"))
        conn.execute(text("ALTER TABLE import_batches RENAME TO import_batches_legacy_path_key"))
        conn.execute(text("PRAGMA legacy_alter_table=OFF"))
        conn.execute(
            text(
                """
                CREATE TABLE import_batches (
                    id INTEGER NOT NULL,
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
                    PRIMARY KEY (id),
                    FOREIGN KEY(platform_account_id) REFERENCES platform_accounts (id),
                    CONSTRAINT uq_import_batch_account_file_path_fingerprint
                        UNIQUE (platform_account_id, file_path, file_fingerprint)
                )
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
                    error_message,
                    created_at,
                    processed_at
                )
                SELECT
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
                    error_message,
                    created_at,
                    processed_at
                FROM import_batches_legacy_path_key
                """
            )
        )
        conn.execute(text("DROP TABLE import_batches_legacy_path_key"))
        conn.execute(text("CREATE INDEX ix_import_batches_platform_account_id ON import_batches (platform_account_id)"))
        conn.execute(text("CREATE INDEX ix_import_batches_file_fingerprint ON import_batches (file_fingerprint)"))
        conn.execute(text("PRAGMA foreign_keys=ON"))


def ensure_compatible_schema(engine: Engine) -> None:
    inspector = inspect(engine)
    table_names = inspector.get_table_names()
    if engine.dialect.name == "sqlite" and "import_batches" in table_names:
        _sqlite_rebuild_import_batches_for_fingerprint_key(engine)
        inspector = inspect(engine)
        table_names = inspector.get_table_names()

    with engine.begin() as conn:
        if "orders" in table_names:
            existing_columns = {column["name"] for column in inspector.get_columns("orders")}
            for column in ORDER_COMPAT_COLUMNS:
                if column.name in existing_columns:
                    continue
                ddl = str(CreateColumn(column).compile(dialect=engine.dialect))
                conn.execute(text(f"ALTER TABLE orders ADD COLUMN {ddl}"))

        if "email_outbox" in table_names:
            outbox_columns = {column["name"] for column in inspector.get_columns("email_outbox")}
            for column in EMAIL_OUTBOX_COMPAT_COLUMNS:
                if column.name in outbox_columns:
                    continue
                ddl = str(CreateColumn(column).compile(dialect=engine.dialect))
                conn.execute(text(f"ALTER TABLE email_outbox ADD COLUMN {ddl}"))
            conn.execute(
                text(
                    """
                    CREATE UNIQUE INDEX IF NOT EXISTS uq_email_outbox_order_travel_reminder
                    ON email_outbox (order_id)
                    WHERE email_type = 'travel_reminder' AND order_id IS NOT NULL
                    """
                )
            )

        if "import_batches" in table_names:
            _drop_legacy_import_batch_path_key(conn, engine.dialect.name)
            conn.execute(
                text(
                    f"""
                    CREATE UNIQUE INDEX IF NOT EXISTS {IMPORT_BATCH_FINGERPRINT_KEY_NAME}
                    ON import_batches (platform_account_id, file_path, file_fingerprint)
                    """
                )
            )

        if "import_exceptions" in table_names:
            exception_columns = {column["name"] for column in inspector.get_columns("import_exceptions")}
            for column in IMPORT_EXCEPTION_COMPAT_COLUMNS:
                if column.name in exception_columns:
                    continue
                ddl = str(CreateColumn(column).compile(dialect=engine.dialect))
                conn.execute(text(f"ALTER TABLE import_exceptions ADD COLUMN {ddl}"))

        if "import_file_analyses" in table_names:
            analysis_columns = {column["name"] for column in inspector.get_columns("import_file_analyses")}
            for column in IMPORT_FILE_ANALYSIS_COMPAT_COLUMNS:
                if column.name in analysis_columns:
                    continue
                ddl = str(CreateColumn(column).compile(dialect=engine.dialect))
                conn.execute(text(f"ALTER TABLE import_file_analyses ADD COLUMN {ddl}"))
            conn.execute(
                text(
                    """
                    UPDATE import_file_analyses
                    SET import_method = 'directory_scan'
                    WHERE import_method IS NULL OR import_method = ''
                    """
                )
            )
            conn.execute(
                text(
                    """
                    UPDATE import_file_analyses
                    SET original_file_name = file_name
                    WHERE original_file_name IS NULL OR original_file_name = ''
                    """
                )
            )

        if "ai_preprocess_settings" in table_names:
            ai_setting_columns = {column["name"] for column in inspector.get_columns("ai_preprocess_settings")}
            for column in AI_PREPROCESS_SETTING_COMPAT_COLUMNS:
                if column.name in ai_setting_columns:
                    continue
                ddl = str(CreateColumn(column).compile(dialect=engine.dialect))
                conn.execute(text(f"ALTER TABLE ai_preprocess_settings ADD COLUMN {ddl}"))
            conn.execute(
                text(
                    """
                    UPDATE ai_preprocess_settings
                    SET order_enabled = enabled
                    WHERE order_enabled IS NULL
                    """
                )
            )
            conn.execute(
                text(
                    """
                    UPDATE ai_preprocess_settings
                    SET email_enabled = enabled
                    WHERE email_enabled IS NULL
                    """
                )
            )
            AI_PROVIDER_CONFIGS_TABLE.create(bind=conn, checkfirst=True)
            conn.execute(
                text(
                    """
                    INSERT INTO ai_provider_configs (
                        provider,
                        api_key,
                        base_url,
                        timeout_seconds,
                        created_at,
                        updated_at
                    )
                    SELECT
                        LOWER(TRIM(provider)),
                        api_key,
                        base_url,
                        COALESCE(timeout_seconds, 300),
                        created_at,
                        updated_at
                    FROM ai_preprocess_settings
                    WHERE provider IS NOT NULL
                      AND TRIM(provider) != ''
                      AND NOT EXISTS (
                          SELECT 1
                          FROM ai_provider_configs
                          WHERE ai_provider_configs.provider = LOWER(TRIM(ai_preprocess_settings.provider))
                      )
                    """
                )
            )

        AI_PROVIDER_CONFIGS_TABLE.create(bind=conn, checkfirst=True)
        AI_USAGE_RECORDS_TABLE.create(bind=conn, checkfirst=True)

        if "users" in table_names:
            user_columns = {column["name"] for column in inspector.get_columns("users")}
            for column in USER_COMPAT_COLUMNS:
                if column.name in user_columns:
                    continue
                ddl = str(CreateColumn(column).compile(dialect=engine.dialect))
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {ddl}"))
            conn.execute(text("UPDATE users SET is_active = 1 WHERE is_active IS NULL"))

        if "user_sessions" in table_names:
            session_columns = {column["name"] for column in inspector.get_columns("user_sessions")}
            for column in USER_SESSION_COMPAT_COLUMNS:
                if column.name in session_columns:
                    continue
                ddl = str(CreateColumn(column).compile(dialect=engine.dialect))
                conn.execute(text(f"ALTER TABLE user_sessions ADD COLUMN {ddl}"))

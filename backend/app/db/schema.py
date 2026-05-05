from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text, inspect, text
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


def ensure_compatible_schema(engine: Engine) -> None:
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
            conn.execute(
                text(
                    """
                    CREATE UNIQUE INDEX IF NOT EXISTS uq_import_batch_account_file_path
                    ON import_batches (platform_account_id, file_path)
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

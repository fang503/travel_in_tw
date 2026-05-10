from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ImportFileAnalysis(Base):
    __tablename__ = "import_file_analyses"
    __table_args__ = (
        UniqueConstraint(
            "platform_account_id",
            "file_path",
            name="uq_import_file_analysis_account_path",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    platform_account_id: Mapped[int] = mapped_column(ForeignKey("platform_accounts.id"), index=True)
    file_name: Mapped[str] = mapped_column(String(255))
    original_file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_path: Mapped[str] = mapped_column(Text)
    file_fingerprint: Mapped[str] = mapped_column(String(64), index=True)
    analysis_status: Mapped[str] = mapped_column(String(32), default="unimportable")
    import_method: Mapped[str] = mapped_column(String(32), default="directory_scan")
    summary: Mapped[str] = mapped_column(Text, default="")
    detail_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    normalized_file_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    transformed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

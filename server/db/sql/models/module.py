from sqlalchemy import Boolean, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from server.db.sql.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Module(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "modules"
    __table_args__ = (
        UniqueConstraint("name", name="uq_modules_name"),
        UniqueConstraint("key", name="uq_modules_key"),
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    key: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255))
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

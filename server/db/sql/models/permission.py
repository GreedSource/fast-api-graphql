from sqlalchemy import ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from server.db.sql.models.action import Action
from server.db.sql.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from server.db.sql.models.module import Module


class Permission(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "permissions"
    __table_args__ = (
        UniqueConstraint("module_id", "action_id", name="uq_permissions_module_action"),
    )

    module_id: Mapped[str] = mapped_column(ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)
    action_id: Mapped[str] = mapped_column(ForeignKey("actions.id", ondelete="CASCADE"), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    module: Mapped[Module] = relationship()
    action: Mapped[Action] = relationship()

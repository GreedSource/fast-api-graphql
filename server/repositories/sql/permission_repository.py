from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from server.db.sql.models import Permission
from server.repositories.common.contracts import PermissionRepositoryContract
from server.repositories.common.results import DeleteResult
from server.repositories.sql.base import SQLRepositoryBase


class SQLPermissionRepository(SQLRepositoryBase, PermissionRepositoryContract):
    async def create(self, data: dict):
        async with self._session_factory() as session:
            permission = Permission(**data)
            session.add(permission)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("permissions", error)
            return permission.id

    async def find_all(self):
        async with self._session_factory() as session:
            result = await session.execute(
                select(Permission)
                .options(selectinload(Permission.module), selectinload(Permission.action))
                .order_by(Permission.created_at.asc())
            )
            permissions = result.scalars().all()
            return [self._serialize(permission) for permission in permissions]

    async def find_one(self, filter_: dict):
        async with self._session_factory() as session:
            query = select(Permission)
            for field, value in filter_.items():
                query = query.where(getattr(Permission, field) == value)
            result = await session.execute(query.limit(1))
            permission = result.scalar_one_or_none()
            return self._serialize(permission) if permission else None

    async def delete(self, permission_id: str):
        async with self._session_factory() as session:
            result = await session.execute(delete(Permission).where(Permission.id == permission_id))
            await session.commit()
            return DeleteResult(deleted_count=result.rowcount or 0)

    async def delete_by_module(self, module_id: str):
        async with self._session_factory() as session:
            result = await session.execute(delete(Permission).where(Permission.module_id == module_id))
            await session.commit()
            return DeleteResult(deleted_count=result.rowcount or 0)

    async def delete_by_action(self, action_id: str):
        async with self._session_factory() as session:
            result = await session.execute(delete(Permission).where(Permission.action_id == action_id))
            await session.commit()
            return DeleteResult(deleted_count=result.rowcount or 0)

    def _serialize(self, permission: Permission) -> dict:
        return {
            "_id": permission.id,
            "description": permission.description,
            "moduleId": permission.module_id,
            "actionId": permission.action_id,
            "moduleKey": permission.module.key,
            "actionKey": permission.action.key,
        }

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from server.db.sql.models import Permission, Role
from server.repositories.common.contracts import RoleRepositoryContract
from server.repositories.common.results import DeleteResult
from server.repositories.sql.base import SQLRepositoryBase


class SQLRoleRepository(SQLRepositoryBase, RoleRepositoryContract):
    async def create(self, role_data: dict):
        async with self._session_factory() as session:
            role = Role(**role_data)
            session.add(role)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("roles", error)
            return role.id

    async def find_by_id(self, role_id: str):
        async with self._session_factory() as session:
            result = await session.execute(
                select(Role)
                .where(Role.id == role_id)
                .options(
                    selectinload(Role.permissions).selectinload(Permission.module),
                    selectinload(Role.permissions).selectinload(Permission.action),
                )
            )
            role = result.scalar_one_or_none()
            return self._serialize(role) if role else None

    async def find_by_name(self, name: str):
        async with self._session_factory() as session:
            result = await session.execute(select(Role).where(Role.name == name))
            role = result.scalar_one_or_none()
            return self._serialize(role) if role else None

    async def find_all(self):
        async with self._session_factory() as session:
            result = await session.execute(
                select(Role)
                .options(
                    selectinload(Role.permissions).selectinload(Permission.module),
                    selectinload(Role.permissions).selectinload(Permission.action),
                )
                .order_by(Role.name.asc())
            )
            roles = result.scalars().all()
            return [self._serialize(role) for role in roles]

    async def update(self, role_id: str, update_data: dict):
        async with self._session_factory() as session:
            role = await session.get(Role, role_id)
            if role is None:
                return None
            for field, value in update_data.items():
                setattr(role, field, value)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("roles", error)
            await session.refresh(role)
            return self._serialize(role)

    async def add_permissions(self, role_id: str, permission_ids: list[str]):
        async with self._session_factory() as session:
            role = await session.get(
                Role,
                role_id,
                options=[
                    selectinload(Role.permissions).selectinload(Permission.module),
                    selectinload(Role.permissions).selectinload(Permission.action),
                ],
            )
            if role is None:
                return False
            result = await session.execute(select(Permission).where(Permission.id.in_(permission_ids)))
            permissions = result.scalars().all()
            current_ids = {permission.id for permission in role.permissions}
            role.permissions.extend(permission for permission in permissions if permission.id not in current_ids)
            await session.commit()
            return True

    async def remove_permissions(self, role_id: str, permission_ids: list[str]):
        async with self._session_factory() as session:
            role = await session.get(Role, role_id, options=[selectinload(Role.permissions)])
            if role is None:
                return False
            role.permissions = [permission for permission in role.permissions if permission.id not in permission_ids]
            await session.commit()
            return True

    async def delete(self, role_id: str):
        async with self._session_factory() as session:
            result = await session.execute(delete(Role).where(Role.id == role_id))
            await session.commit()
            return DeleteResult(deleted_count=result.rowcount or 0)

    def _serialize(self, role: Role) -> dict:
        return {
            "_id": role.id,
            "name": role.name,
            "description": role.description,
            "active": role.active,
            "permissions": [
                {
                    "type": permission.module.key,
                    "action": permission.action.key,
                }
                for permission in role.permissions
            ],
        }

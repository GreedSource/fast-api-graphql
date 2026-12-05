from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from server.db.sql.models import Permission, Role, User
from server.repositories.common.contracts import UserRepositoryContract
from server.repositories.common.results import DeleteResult
from server.repositories.sql.base import SQLRepositoryBase


class SQLUserRepository(SQLRepositoryBase, UserRepositoryContract):
    async def create(self, user_data: dict):
        async with self._session_factory() as session:
            user = User(**user_data)
            session.add(user)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("users", error)
            return user.id

    async def find_by_email(self, email: str):
        async with self._session_factory() as session:
            result = await session.execute(select(User).where(User.email == email))
            user = result.scalar_one_or_none()
            return self._serialize_auth_user(user) if user else None

    async def find_by_id(self, user_id: str):
        async with self._session_factory() as session:
            user = await session.get(User, user_id)
            return self._serialize_auth_user(user) if user else None

    async def find_all(self):
        return await self.aggregate_users_with_roles()

    async def aggregate_users_with_roles(self):
        async with self._session_factory() as session:
            result = await session.execute(select(User).options(selectinload(User.role)).order_by(User.name.asc()))
            users = result.scalars().all()
            return [self._serialize_user_with_role(user) for user in users]

    async def aggregate_user_with_role(self, user_id: str):
        async with self._session_factory() as session:
            result = await session.execute(
                select(User).where(User.id == user_id).options(selectinload(User.role))
            )
            user = result.scalar_one_or_none()
            return self._serialize_user_with_role(user) if user else None

    async def aggregate_user_with_role_permissions(self, user_id: str):
        async with self._session_factory() as session:
            result = await session.execute(
                select(User)
                .where(User.id == user_id)
                .options(
                    selectinload(User.role)
                    .selectinload(Role.permissions)
                    .selectinload(Permission.module),
                    selectinload(User.role)
                    .selectinload(Role.permissions)
                    .selectinload(Permission.action),
                )
            )
            user = result.scalar_one_or_none()
            return self._serialize_user_with_permissions(user) if user else None

    async def update(self, user_id: str, update_data: dict):
        async with self._session_factory() as session:
            user = await session.get(User, user_id)
            if user is None:
                return None
            for field, value in update_data.items():
                setattr(user, field, value)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("users", error)
            await session.refresh(user)
            return self._serialize_auth_user(user)

    async def delete(self, user_id: str):
        async with self._session_factory() as session:
            result = await session.execute(delete(User).where(User.id == user_id))
            await session.commit()
            return DeleteResult(deleted_count=result.rowcount or 0)

    def _serialize_auth_user(self, user: User) -> dict:
        return {
            "_id": user.id,
            "name": user.name,
            "lastname": user.lastname,
            "email": user.email,
            "password": user.password,
            "role_id": user.role_id,
        }

    def _serialize_user_with_role(self, user: User) -> dict:
        role = None
        if user.role is not None:
            role = {
                "_id": user.role.id,
                "name": user.role.name,
                "description": user.role.description,
                "active": user.role.active,
                "permissions": [],
            }
        return {
            "_id": user.id,
            "name": user.name,
            "lastname": user.lastname,
            "email": user.email,
            "role": role,
        }

    def _serialize_user_with_permissions(self, user: User) -> dict:
        role = None
        if user.role is not None:
            role = {
                "_id": user.role.id,
                "name": user.role.name,
                "description": user.role.description,
                "active": user.role.active,
                "permissions": [
                    {
                        "type": permission.module.key,
                        "action": permission.action.key,
                    }
                    for permission in user.role.permissions
                ],
            }
        return {
            "_id": user.id,
            "name": user.name,
            "lastname": user.lastname,
            "email": user.email,
            "role": role,
        }

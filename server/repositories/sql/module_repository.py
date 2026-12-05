from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from server.db.sql.models import Module
from server.repositories.common.contracts import ModuleRepositoryContract
from server.repositories.sql.base import SQLRepositoryBase


class SQLModuleRepository(SQLRepositoryBase, ModuleRepositoryContract):
    async def create(self, data: dict):
        async with self._session_factory() as session:
            module = Module(**data)
            session.add(module)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("modules", error)
            return module.id

    async def find_all(self):
        async with self._session_factory() as session:
            result = await session.execute(select(Module).order_by(Module.name.asc()))
            modules = result.scalars().all()
            return [self._serialize(module) for module in modules]

    async def find_by_id(self, module_id: str):
        async with self._session_factory() as session:
            module = await session.get(Module, module_id)
            return self._serialize(module) if module else None

    async def find_by_key(self, key: str):
        async with self._session_factory() as session:
            result = await session.execute(select(Module).where(Module.key == key))
            module = result.scalar_one_or_none()
            return self._serialize(module) if module else None

    async def update(self, module_id: str, data: dict):
        async with self._session_factory() as session:
            module = await session.get(Module, module_id)
            if module is None:
                return None
            for field, value in data.items():
                setattr(module, field, value)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("modules", error)
            await session.refresh(module)
            return self._serialize(module)

    def _serialize(self, module: Module) -> dict:
        return {
            "_id": module.id,
            "name": module.name,
            "key": module.key,
            "description": module.description,
            "active": module.active,
        }

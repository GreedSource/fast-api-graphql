from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from server.db.sql.models import Action
from server.repositories.common.contracts import ActionRepositoryContract
from server.repositories.sql.base import SQLRepositoryBase


class SQLActionRepository(SQLRepositoryBase, ActionRepositoryContract):
    async def create(self, data: dict):
        async with self._session_factory() as session:
            action = Action(**data)
            session.add(action)
            try:
                await session.commit()
            except IntegrityError as error:
                await session.rollback()
                self._raise_integrity_error("actions", error)
            return action.id

    async def find_all(self):
        async with self._session_factory() as session:
            result = await session.execute(select(Action).order_by(Action.name.asc()))
            actions = result.scalars().all()
            return [self._serialize(action) for action in actions]

    async def find_by_id(self, action_id: str):
        async with self._session_factory() as session:
            action = await session.get(Action, action_id)
            return self._serialize(action) if action else None

    def _serialize(self, action: Action) -> dict:
        return {
            "_id": action.id,
            "name": action.name,
            "key": action.key,
            "description": action.description,
            "active": action.active,
        }

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from server.config.settings import settings
from server.db.sql.models import Base

_engine = None
_session_factory = None


class SQLDatabaseService:
    def get_engine(self):
        global _engine
        if _engine is None:
            _engine = create_async_engine(settings.SQLALCHEMY_DATABASE_URI, future=True)
        return _engine

    def get_session_factory(self):
        global _session_factory
        if _session_factory is None:
            _session_factory = async_sessionmaker(
                bind=self.get_engine(),
                expire_on_commit=False,
            )
        return _session_factory

    async def create_schema(self):
        async with self.get_engine().begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def close(self):
        global _engine, _session_factory
        if _engine is not None:
            await _engine.dispose()
        _engine = None
        _session_factory = None

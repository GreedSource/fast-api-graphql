from server.config.settings import settings
from server.enums.database_engine_enum import DatabaseEngine


class RepositoryFactory:
    def __init__(self, backend: str | DatabaseEngine | None = None):
        selected_backend = backend or settings.DEFAULT_DATABASE_BACKEND
        self.engine = DatabaseEngine(selected_backend)

    def create_user_repository(self):
        if self.engine == DatabaseEngine.SQL:
            from server.repositories.sql.user_repository import SQLUserRepository

            return SQLUserRepository()
        from server.repositories.mongodb.user_repository import MongoUserRepository

        return MongoUserRepository()

    def create_role_repository(self):
        if self.engine == DatabaseEngine.SQL:
            from server.repositories.sql.role_repository import SQLRoleRepository

            return SQLRoleRepository()
        from server.repositories.mongodb.role_repository import MongoRoleRepository

        return MongoRoleRepository()

    def create_module_repository(self):
        if self.engine == DatabaseEngine.SQL:
            from server.repositories.sql.module_repository import SQLModuleRepository

            return SQLModuleRepository()
        from server.repositories.mongodb.module_repository import MongoModuleRepository

        return MongoModuleRepository()

    def create_action_repository(self):
        if self.engine == DatabaseEngine.SQL:
            from server.repositories.sql.action_repository import SQLActionRepository

            return SQLActionRepository()
        from server.repositories.mongodb.action_repository import MongoActionRepository

        return MongoActionRepository()

    def create_permission_repository(self):
        if self.engine == DatabaseEngine.SQL:
            from server.repositories.sql.permission_repository import SQLPermissionRepository

            return SQLPermissionRepository()
        from server.repositories.mongodb.permission_repository import MongoPermissionRepository

        return MongoPermissionRepository()

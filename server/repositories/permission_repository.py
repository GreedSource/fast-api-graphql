from server.repositories.factory import RepositoryFactory


class PermissionRepository:
    def __new__(cls, backend: str | None = None):
        return RepositoryFactory(backend=backend).create_permission_repository()

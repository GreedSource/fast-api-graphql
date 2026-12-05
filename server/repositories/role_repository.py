from server.repositories.factory import RepositoryFactory


class RoleRepository:
    def __new__(cls, backend: str | None = None):
        return RepositoryFactory(backend=backend).create_role_repository()

from server.repositories.factory import RepositoryFactory


class ModuleRepository:
    def __new__(cls, backend: str | None = None):
        return RepositoryFactory(backend=backend).create_module_repository()

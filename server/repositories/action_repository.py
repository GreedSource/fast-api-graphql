from server.repositories.factory import RepositoryFactory


class ActionRepository:
    def __new__(cls, backend: str | None = None):
        return RepositoryFactory(backend=backend).create_action_repository()

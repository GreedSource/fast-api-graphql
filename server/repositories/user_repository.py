from server.repositories.factory import RepositoryFactory


class UserRepository:
    def __new__(cls, backend: str | None = None):
        return RepositoryFactory(backend=backend).create_user_repository()

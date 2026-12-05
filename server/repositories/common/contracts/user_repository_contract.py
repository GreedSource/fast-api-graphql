from abc import ABC, abstractmethod


class UserRepositoryContract(ABC):
    @abstractmethod
    async def create(self, user_data: dict): ...

    @abstractmethod
    async def find_by_email(self, email: str): ...

    @abstractmethod
    async def find_by_id(self, user_id: str): ...

    @abstractmethod
    async def find_all(self): ...

    @abstractmethod
    async def aggregate_users_with_roles(self): ...

    @abstractmethod
    async def aggregate_user_with_role(self, user_id: str): ...

    @abstractmethod
    async def aggregate_user_with_role_permissions(self, user_id: str): ...

    @abstractmethod
    async def update(self, user_id: str, update_data: dict): ...

    @abstractmethod
    async def delete(self, user_id: str): ...

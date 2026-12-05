from abc import ABC, abstractmethod


class RoleRepositoryContract(ABC):
    @abstractmethod
    async def create(self, role_data: dict): ...

    @abstractmethod
    async def find_by_id(self, role_id: str): ...

    @abstractmethod
    async def find_by_name(self, name: str): ...

    @abstractmethod
    async def find_all(self): ...

    @abstractmethod
    async def update(self, role_id: str, update_data: dict): ...

    @abstractmethod
    async def add_permissions(self, role_id: str, permission_ids: list[str]): ...

    @abstractmethod
    async def remove_permissions(self, role_id: str, permission_ids: list[str]): ...

    @abstractmethod
    async def delete(self, role_id: str): ...

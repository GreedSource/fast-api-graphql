from abc import ABC, abstractmethod


class PermissionRepositoryContract(ABC):
    @abstractmethod
    async def create(self, data: dict): ...

    @abstractmethod
    async def find_all(self): ...

    @abstractmethod
    async def find_one(self, filter_: dict): ...

    @abstractmethod
    async def delete(self, permission_id: str): ...

    @abstractmethod
    async def delete_by_module(self, module_id: str): ...

    @abstractmethod
    async def delete_by_action(self, action_id: str): ...

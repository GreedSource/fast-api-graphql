from abc import ABC, abstractmethod


class ModuleRepositoryContract(ABC):
    @abstractmethod
    async def create(self, data: dict): ...

    @abstractmethod
    async def find_all(self): ...

    @abstractmethod
    async def find_by_id(self, module_id: str): ...

    @abstractmethod
    async def find_by_key(self, key: str): ...

    @abstractmethod
    async def update(self, module_id: str, data: dict): ...

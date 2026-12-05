from abc import ABC, abstractmethod


class ActionRepositoryContract(ABC):
    @abstractmethod
    async def create(self, data: dict): ...

    @abstractmethod
    async def find_all(self): ...

    @abstractmethod
    async def find_by_id(self, action_id: str): ...

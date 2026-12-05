from server.decorators.singleton_decorator import singleton
from server.models.module_model import (
    CreateModuleModel,
    ModuleItemModel,
    ModuleListModel,
    UpdateModuleModel,
)
from server.repositories.module_repository import ModuleRepository


@singleton
class ModuleService:
    def __init__(self, backend: str | None = None):
        self.__backend = backend
        self.__repository = ModuleRepository(backend=backend)

    async def create(self, payload: CreateModuleModel):
        inserted_id = await self.__repository.create(payload.model_dump())
        return ModuleItemModel(**payload.model_dump(), _id=str(inserted_id))

    async def update(self, payload: UpdateModuleModel):
        result = await self.__repository.update(payload.id, payload.model_dump(exclude={"id"}, exclude_none=True))
        return ModuleItemModel(**result).model_dump(by_alias=False)

    async def get_all(self):
        modules = await self.__repository.find_all()
        return ModuleListModel.model_validate(modules).model_dump(by_alias=False)

    async def get_one(self, module_id: str):
        module = await self.__repository.find_by_id(module_id)
        if not module:
            return None
        return ModuleItemModel(**module).model_dump(by_alias=False)

    async def find_by_id(self, module_id: str):
        return await self.__repository.find_by_id(module_id)

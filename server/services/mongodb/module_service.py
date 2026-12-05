from server.services.module_service import ModuleService as BaseModuleService


class MongoModuleService(BaseModuleService):
    def __init__(self):
        super().__init__(backend="mongodb")

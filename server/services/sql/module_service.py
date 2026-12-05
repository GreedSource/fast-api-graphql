from server.services.module_service import ModuleService as BaseModuleService


class SQLModuleService(BaseModuleService):
    def __init__(self):
        super().__init__(backend="sql")

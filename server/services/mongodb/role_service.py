from server.services.role_service import RoleService as BaseRoleService


class MongoRoleService(BaseRoleService):
    def __init__(self):
        super().__init__(backend="mongodb")

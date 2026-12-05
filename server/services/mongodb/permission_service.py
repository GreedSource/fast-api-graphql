from server.services.permission_service import PermissionService as BasePermissionService


class MongoPermissionService(BasePermissionService):
    def __init__(self):
        super().__init__(backend="mongodb")

from server.services.permission_service import PermissionService as BasePermissionService


class SQLPermissionService(BasePermissionService):
    def __init__(self):
        super().__init__(backend="sql")

from server.services.auth_service import AuthService as BaseAuthService


class SQLAuthService(BaseAuthService):
    def __init__(self):
        super().__init__(backend="sql")

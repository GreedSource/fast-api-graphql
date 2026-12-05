from server.services.auth_service import AuthService as BaseAuthService


class MongoAuthService(BaseAuthService):
    def __init__(self):
        super().__init__(backend="mongodb")

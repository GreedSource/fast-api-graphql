from server.services.user_service import UserService as BaseUserService


class MongoUserService(BaseUserService):
    def __init__(self):
        super().__init__(backend="mongodb")

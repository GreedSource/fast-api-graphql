from server.services.action_service import ActionService as BaseActionService


class MongoActionService(BaseActionService):
    def __init__(self):
        super().__init__(backend="mongodb")

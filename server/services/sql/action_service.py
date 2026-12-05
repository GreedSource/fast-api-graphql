from server.services.action_service import ActionService as BaseActionService


class SQLActionService(BaseActionService):
    def __init__(self):
        super().__init__(backend="sql")

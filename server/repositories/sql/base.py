from sqlalchemy.exc import IntegrityError

from server.constants.error_messages import DEFAULT_DUPLICATE_MESSAGE, DUPLICATE_ERROR_MESSAGES
from server.enums.http_error_code_enum import HTTPErrorCode
from server.helpers.custom_graphql_exception_helper import CustomGraphQLExceptionHelper
from server.services.sql.database_service import SQLDatabaseService


class SQLRepositoryBase:
    def __init__(self):
        self._database_service = SQLDatabaseService()
        self._session_factory = self._database_service.get_session_factory()

    def _raise_integrity_error(self, collection_name: str, error: IntegrityError):
        message = DUPLICATE_ERROR_MESSAGES.get(collection_name, DEFAULT_DUPLICATE_MESSAGE)
        raise CustomGraphQLExceptionHelper(
            message,
            HTTPErrorCode.CONFLICT,
            details={"collection": collection_name, "error": str(error.orig)},
        ) from error

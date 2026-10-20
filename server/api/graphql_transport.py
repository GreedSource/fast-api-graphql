import json
import logging
from http.cookies import SimpleCookie

from ariadne import graphql
from ariadne.explorer import ExplorerGraphiQL
from ariadne.types import ExecutionResult
from fastapi import APIRouter, BackgroundTasks, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from graphql import parse
from graphql import subscribe as graphql_subscribe

from server.adapters.websocket_request_adapter import WebSocketRequestAdapter
from server.config.settings import settings
from server.enums.http_error_code_enum import HTTPErrorCode
from server.helpers.logger_helper import LoggerHelper
from server.schema import schema
from server.services.user_service import UserService
from server.utils.auth_utils import verify_token
from server.utils.custom_error_formatter_utils import custom_format_error

router = APIRouter()
explorer_html = ExplorerGraphiQL().html(None)
logging.getLogger("ariadne").setLevel(logging.CRITICAL)


def parse_ws_cookies(websocket: WebSocket) -> dict[str, str]:
    cookie_header = websocket.headers.get("cookie", "")
    if not cookie_header:
        return {}

    cookie = SimpleCookie()
    cookie.load(cookie_header)
    return {key: morsel.value for key, morsel in cookie.items()}


async def build_ws_auth_context(websocket: WebSocket, payload: dict | None = None) -> dict:
    payload = payload or {}
    connection_headers = payload.get("headers") or {}
    auth_header = (
        payload.get("authorization")
        or payload.get("Authorization")
        or payload.get("authToken")
        or payload.get("token")
        or connection_headers.get("authorization")
        or connection_headers.get("Authorization")
    )

    ws_headers = {key: value for key, value in websocket.headers.items()}
    ws_cookies = parse_ws_cookies(websocket)
    refresh_token = payload.get("refreshToken") or ws_cookies.get(settings.REFRESH_COOKIE_NAME)

    if auth_header and auth_header.lower().startswith("bearer "):
        access_token = auth_header.split(" ", 1)[1].strip()
    elif auth_header:
        access_token = auth_header.strip()
    else:
        access_token = ws_cookies.get(settings.ACCESS_COOKIE_NAME)

    context = {
        "request": WebSocketRequestAdapter(headers=ws_headers, cookies=ws_cookies),
        "response": None,
        "websocket": websocket,
        "connection_params": payload,
        "access_token": access_token,
        "refresh_token": refresh_token,
        "current_user": None,
    }

    if not access_token:
        return context

    token_payload = verify_token(access_token)
    user_id = token_payload.get("id")
    if not user_id:
        raise ValueError("Token inválido: no contiene id de usuario")

    user = await UserService().get_user(user_id)
    if not user:
        raise ValueError("Usuario no encontrado para la conexión WebSocket")

    context["current_user"] = user
    return context


@router.get("/graphql")
async def graphql_explorer():
    return HTMLResponse(explorer_html)


@router.post("/graphql")
async def graphql_server(request: Request, response: Response, background_tasks: BackgroundTasks):
    data = await request.json()
    operation_name = data.get("operationName", "unnamed")

    LoggerHelper.info(f"GraphQL operation: {operation_name}")

    success, result = await graphql(
        schema,
        data,
        context_value={
            "request": request,
            "response": response,
            "background_tasks": background_tasks,
        },
        debug=request.app.debug,
        error_formatter=custom_format_error,
    )

    status_code = 200 if success else HTTPErrorCode.BAD_REQUEST.status_code
    for error in result.get("errors", []):
        code = error.get("extensions", {}).get("code", "")
        matching_status = next(
            (item.status_code for item in HTTPErrorCode if code == item.code_name),
            HTTPErrorCode.BAD_REQUEST.status_code,
        )
        status_code = matching_status
        if status_code != HTTPErrorCode.BAD_REQUEST.status_code:
            break

    response.status_code = status_code
    response.body = json.dumps(result).encode()
    return response


@router.websocket("/graphql")
async def graphql_websocket(websocket: WebSocket):
    """Serve GraphQL subscriptions over the graphql-transport-ws protocol."""
    await websocket.accept(subprotocol="graphql-transport-ws")
    LoggerHelper.info(f"WS connected from {websocket.client}")
    ws_context = None

    try:
        ws_context = await build_ws_auth_context(websocket)

        while True:
            data = await websocket.receive_json()
            message_type = data.get("type")
            LoggerHelper.info(f"WS msg type: {message_type}")

            if message_type == "connection_init":
                try:
                    ws_context = await build_ws_auth_context(websocket, data.get("payload"))
                    await websocket.send_json({"type": "connection_ack"})
                    LoggerHelper.info("Sent connection_ack")
                except Exception as auth_error:
                    LoggerHelper.error(f"WS auth error: {auth_error}")
                    await websocket.close(code=4401)
                    return
            elif message_type == "subscribe":
                await _handle_subscription(websocket, data, ws_context)

    except WebSocketDisconnect:
        LoggerHelper.info("WS disconnected")
    except Exception as error:
        LoggerHelper.error(f"WS error: {error}")
        close_code = 4401 if ws_context is None else 1011
        try:
            await websocket.close(code=close_code)
        except RuntimeError as close_error:
            LoggerHelper.warning(f"WS close failed: {close_error}")


async def _handle_subscription(websocket: WebSocket, data: dict, ws_context: dict | None) -> None:
    subscription_id = data.get("id")
    payload = data.get("payload", {})
    LoggerHelper.info(f"Subscribe {subscription_id}")

    try:
        document = parse(payload.get("query", ""))
        result = await graphql_subscribe(
            schema,
            document,
            variable_values=payload.get("variables", {}),
            operation_name=payload.get("operationName"),
            context_value=ws_context,
        )

        if isinstance(result, ExecutionResult):
            await websocket.send_json(
                {
                    "id": subscription_id,
                    "type": "error",
                    "payload": [{"message": str(error)} for error in (result.errors or [])],
                }
            )
            return

        async for item in result:
            await websocket.send_json(
                {
                    "id": subscription_id,
                    "type": "next",
                    "payload": {
                        "data": item.data,
                        "errors": [{"message": str(error)} for error in (item.errors or [])] if item.errors else None,
                    },
                }
            )

        await websocket.send_json({"id": subscription_id, "type": "complete"})
    except Exception as error:
        LoggerHelper.error(f"Sub error: {error}")
        await websocket.send_json(
            {
                "id": subscription_id,
                "type": "error",
                "payload": [{"message": str(error)}],
            }
        )

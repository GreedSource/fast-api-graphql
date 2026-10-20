from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


def create_app() -> FastAPI:
    from server.api import api_v1_router
    from server.api.graphql_transport import router as graphql_router
    from server.config.settings import settings
    from server.core.lifespan import lifespan
    from server.helpers.custom_graphql_exception_helper import CustomGraphQLExceptionHelper
    from server.helpers.mail_helper import MailHelper
    from server.helpers.template_helper import TemplateHelper
    from server.middlewares.cookie_logging_middleware import CookieLoggingMiddleware
    from server.middlewares.ws_logger_middleware import WSLoggerMiddleware

    app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG, lifespan=lifespan)

    @app.exception_handler(CustomGraphQLExceptionHelper)
    async def rest_exception_handler(_request: Request, exc: CustomGraphQLExceptionHelper):
        return JSONResponse(
            status_code=exc.status_code,
            content={"status": exc.status_code, "message": exc.message, "code": exc.code, "details": exc.details},
        )

    # ✅ Inicializar MailHelper AQUÍ
    MailHelper().init_app()

    TemplateHelper().init_app()

    # Middleware de logging de cookies
    app.add_middleware(CookieLoggingMiddleware)
    app.add_middleware(WSLoggerMiddleware)

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_v1_router)
    app.include_router(graphql_router)

    @app.get("/")
    async def root():
        return {"status": "Ok", "message": "Welcome!!"}

    @app.get("/ping")
    async def health_check():
        return {"status": "Ok", "message": "Pong"}

    return app

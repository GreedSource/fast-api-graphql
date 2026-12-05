from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ======================
    # APP
    # ======================
    APP_NAME: str = "GraphQL API"
    DEBUG: bool = False

    # ======================
    # JWT
    # ======================
    JWT_SECRET_KEY: str
    JWT_REFRESH_SECRET_KEY: str

    # ======================
    # COOKIES / SESSION
    # ======================
    ACCESS_COOKIE_NAME: str = "access_token"
    REFRESH_COOKIE_NAME: str = "refresh_token"
    SESSION_SECRET_KEY: str
    SESSION_MAX_AGE: int = 86400

    # ======================
    # DATABASES
    # ======================
    DEFAULT_DATABASE_BACKEND: str = "mongodb"
    MONGODB_ENABLED: bool = True
    SQL_ENABLED: bool = True

    # ======================
    # MONGO
    # ======================
    MONGO_URI: str = ""
    MONGO_DB_NAME: str = ""

    # ======================
    # SQL / MYSQL
    # ======================
    SQLALCHEMY_DATABASE_URI: str = "mysql+aiomysql://root:root@mysql:3306/graphql_demo"

    # ======================
    # REDIS
    # ======================
    REDIS_URL: str = "redis://redis:6379/0"

    # ======================
    # MAIL
    # ======================
    MAIL_SERVER: str
    MAIL_PORT: int
    MAIL_USE_TLS: bool = True
    MAIL_USE_SSL: bool = False
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_DEFAULT_SENDER: str

    # ======================
    # FRONTEND
    # ======================
    FRONTEND_URL: str

    # ======================
    # RUN CONTROL
    # ======================
    RUN_SEEDERS: bool = False

    # ======================
    # CORS
    # ======================
    CORS_ORIGINS: list[str] = []

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("DEFAULT_DATABASE_BACKEND")
    @classmethod
    def validate_default_database_backend(cls, value: str) -> str:
        allowed = {"mongodb", "sql"}
        normalized = value.strip().lower()
        if normalized not in allowed:
            raise ValueError(f"DEFAULT_DATABASE_BACKEND must be one of: {', '.join(sorted(allowed))}")
        return normalized

    @model_validator(mode="after")
    def validate_database_settings(self):
        if self.MONGODB_ENABLED:
            if not self.MONGO_URI or not self.MONGO_DB_NAME:
                raise ValueError("MONGO_URI and MONGO_DB_NAME are required when MONGODB_ENABLED=true")

        if self.SQL_ENABLED and not self.SQLALCHEMY_DATABASE_URI:
            raise ValueError("SQLALCHEMY_DATABASE_URI is required when SQL_ENABLED=true")

        if self.DEFAULT_DATABASE_BACKEND == "mongodb" and not self.MONGODB_ENABLED:
            raise ValueError("DEFAULT_DATABASE_BACKEND=mongodb requires MONGODB_ENABLED=true")

        if self.DEFAULT_DATABASE_BACKEND == "sql" and not self.SQL_ENABLED:
            raise ValueError("DEFAULT_DATABASE_BACKEND=sql requires SQL_ENABLED=true")

        return self

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()

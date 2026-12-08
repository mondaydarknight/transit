from piccolo.engine.postgres import PostgresEngine

from backend.core.config import settings

DB = PostgresEngine(config={"dsn": settings.database_url})

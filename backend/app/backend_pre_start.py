import logging

from sqlalchemy import Engine, create_engine, text
from sqlmodel import Session, select
from tenacity import after_log, before_log, retry, stop_after_attempt, wait_fixed

from app.core.db import engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

max_tries = 60 * 5  # 5 minutes
wait_seconds = 1

DATABASE_COLLATION = "Latin1_General_100_CI_AS_SC_UTF8"


@retry(
    stop=stop_after_attempt(max_tries),
    wait=wait_fixed(wait_seconds),
    before=before_log(logger, logging.INFO),
    after=after_log(logger, logging.WARN),
)
def init(db_engine: Engine) -> None:
    try:
        with Session(db_engine) as session:
            # Try to create session to check if DB is awake
            session.exec(select(1))
    except Exception as e:
        logger.error(e)
        raise e


@retry(
    stop=stop_after_attempt(max_tries),
    wait=wait_fixed(wait_seconds),
    before=before_log(logger, logging.INFO),
    after=after_log(logger, logging.WARN),
)
def ensure_database(db_engine: Engine) -> None:
    """Create the application database on SQL Server if it does not exist yet.

    Unlike the PostgreSQL image (POSTGRES_DB), the SQL Server image does not
    create a database from an environment variable.
    """
    db_name = db_engine.url.database
    if not db_name or not db_name.replace("_", "").isalnum():
        raise ValueError(f"Invalid database name in DATABASE_URL: {db_name!r}")
    master_engine = create_engine(
        db_engine.url.set(database="master"), isolation_level="AUTOCOMMIT"
    )
    try:
        with master_engine.connect() as connection:
            exists = connection.execute(
                text("SELECT DB_ID(:name)"), {"name": db_name}
            ).scalar()
            if exists is None:
                logger.info(f"Creating database {db_name}")
                # UTF-8 collation keeps Vietnamese text intact in VARCHAR columns
                connection.execute(
                    text(f"CREATE DATABASE [{db_name}] COLLATE {DATABASE_COLLATION}")
                )
    except Exception as e:
        logger.error(e)
        raise e
    finally:
        master_engine.dispose()


def main() -> None:
    logger.info("Initializing service")
    ensure_database(engine)
    init(engine)
    logger.info("Service finished initializing")


if __name__ == "__main__":
    main()

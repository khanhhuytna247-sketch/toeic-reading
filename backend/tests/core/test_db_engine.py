from sqlalchemy import text

from app.core.db import engine


def test_pool_checks_connections_before_use() -> None:
    # an idle connection dropped by the network must not fail a request (08S01)
    assert engine.pool._pre_ping is True
    assert engine.pool._recycle == 1800


def test_dropped_pooled_connection_is_replaced() -> None:
    with engine.connect() as conn:
        dbapi = conn.connection.dbapi_connection
        assert conn.execute(text("SELECT 1")).scalar() == 1
    # simulate the network dropping the idle connection kept by the pool
    assert dbapi is not None
    dbapi.close()
    with engine.connect() as conn:
        assert conn.execute(text("SELECT 1")).scalar() == 1

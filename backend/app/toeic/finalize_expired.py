"""Submit every attempt whose deadline (or exam close time) has passed.

Attempts are already finalized on the next request that touches them; this
script makes it happen without any request, e.g. from Windows Task Scheduler
or cron every minute:

    uv run python -m app.toeic.finalize_expired
"""

import logging

from sqlmodel import Session

from app.core.db import engine
from app.toeic.student_service import finalize_expired

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


def main() -> None:
    with Session(engine) as session:
        count = finalize_expired(session)
    logger.info(f"Finalized {count} expired attempt(s)")


if __name__ == "__main__":
    main()

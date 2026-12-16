import argparse
import logging
from datetime import UTC, datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from .database import engine
from .sync import tick, worker_tick


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("apscheduler").setLevel(logging.ERROR)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--once", action="store_true", help="Pede uma coleta manual e encerra"
    )
    args = parser.parse_args()
    if args.once:
        with engine().connect() as db:
            print(
                tick(db, manual=True) or "Aguarde o intervalo ou a execução em curso."
            )
        return
    scheduler = BlockingScheduler(timezone=UTC)
    scheduler.add_job(
        worker_tick,
        "interval",
        seconds=5,
        coalesce=True,
        max_instances=1,
        next_run_time=datetime.now(UTC),
    )
    scheduler.start()


if __name__ == "__main__":
    main()

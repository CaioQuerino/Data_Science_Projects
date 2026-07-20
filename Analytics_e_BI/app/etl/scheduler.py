import logging
import os

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

from app.etl.pipeline import run_pipeline

load_dotenv()

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/etl_scheduler.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

scheduler = BlockingScheduler()


CRON_HOUR = int(os.getenv("CRON_HOUR"))
CRON_MINUTE = int(os.getenv("CRON_MINUTE"))


@scheduler.scheduled_job(
    CronTrigger(
        hour=CRON_HOUR,
        minute=CRON_MINUTE,
    )
)
def execute_pipeline():

    logger.info("Disparando execução agendada.")

    run_pipeline()

    logger.info("Execução concluída.")


if __name__ == "__main__":

    logger.info("Scheduler iniciado.")

    scheduler.start()

    execute_pipeline()
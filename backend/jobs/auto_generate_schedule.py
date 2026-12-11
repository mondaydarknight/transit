import asyncio
import logging
from pathlib import Path

from backend.api.deps import get_vehicle_schedule_service
from backend.core.db import DB

CSV_PATH = Path(__file__).with_name("schedule_0800_1800.csv")


async def _run() -> None:
    await DB.start_connection_pool()
    try:
        schedules = await get_vehicle_schedule_service().auto_generate_schedules(
            CSV_PATH
        )
        logging.info("Created %d vehicle schedules", len(schedules))
    finally:
        await DB.close_connection_pool()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(_run())

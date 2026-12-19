from datetime import date
from typing import Iterable

from dateutil.relativedelta import relativedelta
import requests

from config.settings import (
    AEMO_HISTORY_YEARS,
    AEMO_S3_PREFIX,
    AEMO_STATES,
    AEMO_URL,
)
from .s3 import S3Storage


class AEMOIngestor:
    def __init__(
        self,
        storage: S3Storage | None = None,
    ) -> None:
        self.storage = storage or S3Storage()

    def ingest_history(
        self,
        years: int = AEMO_HISTORY_YEARS,
        states: Iterable[str] = AEMO_STATES,
    ) -> list[str]:
        today = date.today()
        current_month = (today - relativedelta(years=years)).replace(day=1)
        last_month = (today.replace(day=1) - relativedelta(months=1))
        states = tuple(states)
        uploaded: list[str] = []

        while current_month <= last_month:
            for state in states:
                filename = (
                    f"PRICE_AND_DEMAND__{current_month.year}"
                    f"{current_month.month:02d}_{state}1.csv"
                )
                url = f"{AEMO_URL}{filename}"
                object_name = f"{state}_{current_month.year}{current_month.month:02d}.csv"
                key = f"{AEMO_S3_PREFIX}/{object_name}"

                with requests.get(url, stream=True) as response:
                    response.raw.decode_content = True
                    uploaded.append(
                        self.storage.upload_fileobj(
                            response.raw,
                            key,
                            content_type=response.headers.get("Content-Type"),
                        )
                    )

            current_month += relativedelta(months=1)

        return uploaded

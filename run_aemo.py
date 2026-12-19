from config.settings import AEMO_S3_PREFIX
from src.ingestion.aemo import AEMOIngestor
from src.ingestion.s3 import S3Storage


storage = S3Storage()
existing_keys = storage.list_objects(prefix=f"{AEMO_S3_PREFIX}/")
deleted_count = storage.delete_objects(existing_keys)
uploaded_files = AEMOIngestor(storage=storage).ingest_history()

print(f"Deleted {deleted_count} old AEMO files and uploaded {len(uploaded_files)} renamed files.")
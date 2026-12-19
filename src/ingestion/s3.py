from pathlib import Path
from typing import BinaryIO, Iterable

import boto3

from config.settings import AWS_REGION, S3_BUCKET


class S3Storage:
	def __init__(self, bucket: str = S3_BUCKET, region: str = AWS_REGION) -> None:
		self.bucket = bucket
		self.client = boto3.client("s3", region_name=region)

	def upload_file(self, file_path: str | Path, key: str | None = None) -> str:
		path = Path(file_path)
		object_key = key or path.name
		self.client.upload_file(str(path), self.bucket, object_key)
		return f"s3://{self.bucket}/{object_key}"

	def upload_fileobj(
		self,
		file_obj: BinaryIO,
		key: str,
		content_type: str | None = None,
	) -> str:
		extra_args = {"ContentType": content_type} if content_type else None
		self.client.upload_fileobj(
			file_obj,
			self.bucket,
			key,
			ExtraArgs=extra_args,
		)
		return f"s3://{self.bucket}/{key}"

	def download_file(self, key: str, file_path: str | Path) -> Path:
		path = Path(file_path)
		path.parent.mkdir(parents=True, exist_ok=True)
		self.client.download_file(self.bucket, key, str(path))
		return path

	def list_objects(self, prefix: str = "") -> list[str]:
		paginator = self.client.get_paginator("list_objects_v2")
		keys = []
		for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix):
			keys.extend(item["Key"] for item in page.get("Contents", []))
		return keys

	def delete_objects(self, keys: Iterable[str]) -> int:
		object_keys = list(keys)
		deleted_count = 0
		for start in range(0, len(object_keys), 1000):
			batch = object_keys[start : start + 1000]
			response = self.client.delete_objects(
				Bucket=self.bucket,
				Delete={"Objects": [{"Key": key} for key in batch]},
			)
			errors = response.get("Errors", [])
			if errors:
				raise RuntimeError(f"S3 failed to delete objects: {errors}")
			deleted_count += len(response.get("Deleted", []))
		return deleted_count





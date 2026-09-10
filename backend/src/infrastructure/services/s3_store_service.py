import base64
import typing

import aioboto3
from botocore.exceptions import ClientError

if typing.TYPE_CHECKING:
    from src.config import S3Config


class AsyncS3StorageHandler:
    def __init__(self, s3_config: S3Config):
        self._access_key = s3_config.access_key
        self._secret_access_key = s3_config.secret_key
        self._region_name = s3_config.region_name
        self._bucket_name = s3_config.bucket_name

        self._session = aioboto3.Session(
            aws_access_key_id=self._access_key,
            aws_secret_access_key=self._secret_access_key,
            region_name=self._region_name,
        )

    async def upload_file(self, local_path):
        async with self._session.client("s3") as s3:
            s3_key = local_path.name
            await s3.upload_file(
                local_path,
                self._bucket_name,
                local_path.name,
            )
            print("Upload completed successfully!")
            file_url = f"https://{self._bucket_name}/{s3_key}"
            return file_url

    async def download_file(self, s3_key):
        async with self._session.client("s3") as s3:
            try:
                print(f"Скачивание s3://{self._bucket_name}/{s3_key}...")

                # await s3.download_file(self._bucket_name, s3_key, s3_key)
                response = await s3.get_object(Bucket=self._bucket_name, Key=s3_key)
                file_bytes = await response["Body"].read()
                return base64.b64encode(file_bytes).decode("utf-8")

                # return await s3.get_object(self._bucket_name, s3_key)
                print(f"Файл успешно скачан и сохранен как: {s3_key}")

            except ClientError as e:
                if e.response["Error"]["Code"] == "404":
                    print("Ошибка: Файл не найден в указанном бакете S3.")
                else:
                    print(f"Произошла ошибка AWS: {e}")

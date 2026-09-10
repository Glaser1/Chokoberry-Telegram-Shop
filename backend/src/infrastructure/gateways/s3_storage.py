import aioboto3

from src.application.interfaces import S3ImageSaver
from src.config import S3Config
from src.domain.entities import UploadedImage


class S3StorageGateway(S3ImageSaver):
    def __init__(self, config: S3Config):
        self._access_key = config.access_key
        self._secret_access_key = config.secret_key
        self._region_name = config.region_name
        self._bucket_name = config.bucket_name

        self._session = aioboto3.Session(
            aws_access_key_id=self._access_key,
            aws_secret_access_key=self._secret_access_key,
            region_name=self._region_name,
        )

    async def save(self, image: UploadedImage) -> str:
        async with self._session.client("s3") as s3:
            s3_key = image.filename
            await s3.upload_fileobj(
                Fileobj=image.file,
                Bucket=self._bucket_name,
                Key=s3_key,
            )
            print("Upload completed successfully!")
            return s3_key

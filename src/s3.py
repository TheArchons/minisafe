from botocore.config import Config

from src.settings import settings
import boto3

s3 = boto3.client(
    's3',
    region_name=settings.s3_region_name,
    endpoint_url=settings.s3_endpoint_url,
    aws_access_key_id=settings.aws_access_key_id,
    aws_secret_access_key=settings.aws_secret_access_key,
    config=Config(
        signature_version="s3v4",
        s3={"addressing_style": "virtual"},
    ),
)

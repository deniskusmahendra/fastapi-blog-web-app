from io import BytesIO

from botocore.exceptions import BotoCoreError, ClientError

from fastapi_blog_web_app.config import settings
from fastapi_blog_web_app.image_utils import _get_s3_client  # adjust to your real path


def check_s3_connection():
    s3 = _get_s3_client()

    print(f"Bucket: {settings.r2_bucket_name}")
    print(f"Region: {settings.r2_region}")
    print()

    test_key = "profile_pics/test.txt"

    try:
        s3.upload_fileobj(
            BytesIO(b"test"),
            settings.r2_bucket_name,
            test_key,
            ExtraArgs={"ContentType": "text/plain"},
        )
        print("Upload: SUCCESS")
    except (BotoCoreError, ClientError) as exc:
        print(f"Upload: FAILED - {exc}")
        return

    try:
        s3.delete_object(Bucket=settings.r2_bucket_name, Key=test_key)
        print("Delete: SUCCESS")
    except (BotoCoreError, ClientError) as exc:
        print(f"Delete: FAILED - {exc}")
        return

    print()
    print("All tests passed! Your R2 configuration is working.")


if __name__ == "__main__":
    check_s3_connection()
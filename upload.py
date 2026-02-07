import boto3
import os
from pathlib import Path

# =========================
# ✏️ 여기에만 값 입력
# =========================
ENDPOINT_URL = "http://localhost:9000"   # MinIO: http://localhost:9000
ACCESS_KEY = "testuser"
SECRET_KEY = "testpassword"

BUCKET = "silkloan"
S3_KEY_PREFIX = "raw"
# =========================


def upload_file(local_path: str):
    path = Path(local_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    s3 = boto3.client(
        "s3",
        endpoint_url=ENDPOINT_URL,
        aws_access_key_id=ACCESS_KEY,
        aws_secret_access_key=SECRET_KEY,
    )

    s3_key = f"{S3_KEY_PREFIX}/{path.name}"

    print(f"Uploading: {path} → s3://{BUCKET}/{s3_key}")

    s3.upload_file(
        Filename=str(path),
        Bucket=BUCKET,
        Key=s3_key,
    )

    print("✅ Upload completed")


if __name__ == "__main__":
    local_file_path = input("업로드할 파일 경로를 입력하세요: ").strip()
    upload_file(local_file_path)

# minio

ipTIME NAS에 마운트된 MinIO를 S3 API로 사용하는 스토리지 레이어 (boto3 / Prefect / Backend 연동).

## 아키텍처

```mermaid
flowchart TB
  NAS["ipTIME NAS (HDD2)\n모델: A9004M"]
  SMB["/Volumes/HDD2/minio\nSMB 마운트"]
  MinIO["MinIO Server\nDocker"]
  Clients["boto3 / Prefect / Backend"]
  NAS -->|SMB| SMB
  SMB --> MinIO
  MinIO -->|S3 API| Clients
```

- **NAS**: ipTIME A9004M 공유기의 NAS(HDD2) 볼륨
- **SMB**: Mac에 `/Volumes/HDD2/minio` (또는 하위 경로)로 마운트. 실제 마운트 경로는 환경에 따라 `nas/minio` 등 하위 경로일 수 있음
- **MinIO**: 위 경로를 데이터 디렉터리로 사용 ([docker-compose.yml](docker-compose.yml)의 volume). S3 호환 API(9000) 제공
- **클라이언트**: boto3, Prefect, Backend 등이 동일 엔드포인트(`endpoint_url`)와 자격증명으로 S3 API 호출

## 사전 요구 사항

- Docker (MinIO 서버 실행)
- ipTIME NAS SMB 마운트 완료 (`/Volumes/HDD2/...`)
- Python 3.13+, [uv](https://github.com/astral-sh/uv) ([pyproject.toml](pyproject.toml) 기준)

## 설정 및 실행

### MinIO 서버

```bash
docker compose up -d
```

- S3 API: 포트 **9000**
- Web Console: 포트 **9001**

### 데이터 경로

`docker-compose.yml`에서 MinIO 데이터 디렉터리: `/Volumes/HDD2/nas/minio:/data`. NAS 마운트 경로는 환경에 맞게 수정.

### 파일 업로드 (upload.py)

[upload.py](upload.py) 상단에서 다음 값을 설정한 뒤 실행:

- `ENDPOINT_URL`: MinIO S3 API 주소 (예: `http://localhost:9000`)
- `ACCESS_KEY`, `SECRET_KEY`: MinIO 자격증명 (docker-compose 기본값: testuser / testpassword)
- `BUCKET`, `S3_KEY_PREFIX`: 버킷 이름과 키 접두사

```bash
uv run upload.py
```

버킷이 없으면 MinIO Web Console (http://localhost:9001)에서 먼저 생성.

### Prefect / Backend 연동

동일한 `endpoint_url`, `ACCESS_KEY`, `SECRET_KEY`를 사용해 S3 호환 스토리지로 접근하면 됨.

## 포트 및 설정 요약

| 포트 | 용도 |
|------|------|
| 9000 | S3 API (boto3 등 클라이언트) |
| 9001 | MinIO Web Console |

기본 자격증명은 docker-compose 기준 `testuser` / `testpassword`. 운영 환경에서는 반드시 변경할 것.

## 문제 해결

- **"S3 API Requests must be made to API port"**: S3 API는 포트 **9000**을 사용. Web Console(9001)이 아닌 9000으로 `ENDPOINT_URL` 설정 확인.
- **NoSuchBucket**: 사용하는 버킷 이름이 MinIO에 없음. Web Console(9001)에서 버킷 생성 후 재시도.

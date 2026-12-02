import os
from collections.abc import AsyncGenerator

os.environ["DATABASE_URL"] = (
    "postgresql+psycopg://bloguser:DSAMavYnix09062026@localhost/test_blogdb"
)
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"

os.environ["R2_BUCKET_NAME"] = "test-bucket"
os.environ["R2_ACCESS_KEY_ID"] = "testing"
os.environ["R2_SECRET_ACCESS_KEY"] = "testing"
os.environ["R2_ENDPOINT_URL"] = "https://s3.amazonaws.com"
os.environ["R2_PUBLIC_URL"] = "https://test-bucket.example.com"
os.environ["R2_REGION"] = "us-east-1"

os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"

import boto3
import pytest
from httpx import ASGITransport, AsyncClient
from moto import mock_aws
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from fastapi_blog_web_app.database import Base, get_db
from fastapi_blog_web_app.main import app

pytest_plugins = ["anyio"]


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

@pytest.fixture(scope="session")
def test_engine():
    engine = create_async_engine(
        os.environ["DATABASE_URL"],
        poolclass=NullPool,
    )
    return engine



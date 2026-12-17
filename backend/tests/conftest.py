"""Pytest fixtures for VeriNexus AI using an isolated MongoDB test database."""

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.database import get_mongo_client, init_indexes, set_database_for_testing  # noqa: E402
from backend.main import app  # noqa: E402


@pytest.fixture()
def test_db():
    """Provide a clean isolated MongoDB test database dropped after each test."""
    client = get_mongo_client()
    db_name = "verinexus_travel_pytest"
    client.drop_database(db_name)
    db = client[db_name]
    init_indexes(db)
    set_database_for_testing(db)
    try:
        yield db
    finally:
        set_database_for_testing(None)
        client.drop_database(db_name)


@pytest.fixture()
def api_client(test_db):
    with TestClient(app) as client:
        yield client

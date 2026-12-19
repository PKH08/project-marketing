import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pipeline import split_sql
from pipeline import run_pipeline


def test_split_sql_returns_complete_statements():
    statements = split_sql("SELECT 1; SELECT 2;")
    assert statements == ["SELECT 1", "SELECT 2"]


def test_pipeline_requires_database_dsn(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="PostgreSQL DSN"):
        run_pipeline()

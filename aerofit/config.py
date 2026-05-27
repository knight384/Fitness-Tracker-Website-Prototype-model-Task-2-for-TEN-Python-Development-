"""
AERO-FIT  ·  config.py
Tiered configuration for development / testing / production.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Shared base configuration."""
    SECRET_KEY                  = os.environ.get("SECRET_KEY", "dev-change-me-in-production")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH          = 16 * 1024 * 1024   # 16 MB file upload cap


class DevelopmentConfig(Config):
    """Local development — SQLite, debug on."""
    DEBUG                       = True
    SQLALCHEMY_DATABASE_URI     = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'instance' / 'aerofit.db'}"
    )
    SQLALCHEMY_ECHO             = False   # set True to log every SQL statement


class TestingConfig(Config):
    """In-memory SQLite for unit tests."""
    TESTING                     = True
    SQLALCHEMY_DATABASE_URI     = "sqlite:///:memory:"
    WTF_CSRF_ENABLED            = False


class ProductionConfig(Config):
    """Production — expects DATABASE_URL env var (PostgreSQL recommended)."""
    DEBUG                       = False
    SQLALCHEMY_DATABASE_URI     = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'instance' / 'aerofit_prod.db'}"
    )


# Map string names → classes (used in create_app / env var)
config_map = {
    "development" : DevelopmentConfig,
    "testing"     : TestingConfig,
    "production"  : ProductionConfig,
    "default"     : DevelopmentConfig,
}

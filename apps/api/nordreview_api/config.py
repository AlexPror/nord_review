from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

_CONFIG_FILE = Path(__file__).resolve()
_API_ROOT = _CONFIG_FILE.parent.parent
_REPO_ROOT = _API_ROOT.parent.parent

# Явная загрузка .env (корень монорепо + apps/api), иначе uvicorn может не подхватить переменные.
load_dotenv(_REPO_ROOT / ".env", encoding="utf-8")
load_dotenv(_API_ROOT / ".env", encoding="utf-8")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(_REPO_ROOT / ".env"), str(_API_ROOT / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: str = "development"
    app_name: str = "NordReview"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    database_url: str = f"sqlite+aiosqlite:///{(_API_ROOT / 'data' / 'nordreview.db').as_posix()}"
    jwt_secret: str = "change-me-min-32-bytes-random-in-production"
    token_encryption_key: str = "change-me-min-32-bytes-random-in-production"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    demo_pdf_path: str = "static/demo/sample.pdf"
    nordreview_public_web_url: str = "http://localhost:5173"
    yandex_disk_public_url: str = "https://disk.yandex.ru/d/USQWzoE6sP0i4A"
    yandex_disk_project_path: str = "МОКАП - 04.06.26"
    yandex_disk_project_code: str = "MOKAP-040626"
    yandex_disk_project_name: str = "МОКАП - 04.06.26"
    auto_import_disk_on_startup: bool = True
    log_level: str = "DEBUG"
    log_file: str = "logs/nordreview.log"

    @property
    def public_web_url(self) -> str:
        return self.nordreview_public_web_url

    @property
    def log_file_path(self) -> Path:
        p = Path(self.log_file)
        if p.is_absolute():
            return p
        return _API_ROOT / self.log_file

    yandex_client_id: str = ""
    yandex_client_secret: str = ""
    yandex_redirect_uri: str = "http://localhost:8000/api/yadisk/oauth/callback"
    yandex_oauth_success_redirect: str = "http://localhost:5173/?yadisk_oauth=1"
    yandex_oauth_scopes: str = "cloud_api:disk.read"
    yadisk_download_max_bytes: int = 120 * 1024 * 1024

    @property
    def yandex_configured(self) -> bool:
        return bool(self.yandex_client_id.strip() and self.yandex_client_secret.strip())

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"

    @property
    def static_root(self) -> Path:
        return _API_ROOT / "static"

    @property
    def demo_pdf_file(self) -> Path:
        p = Path(self.demo_pdf_path)
        if p.is_absolute():
            return p
        return _API_ROOT / self.demo_pdf_path


@lru_cache
def get_settings() -> Settings:
    return Settings()


def validate_production_secrets(settings: Settings) -> None:
    """Fail fast on weak secrets in production (SECURITY.md §2.7)."""
    if not settings.is_production:
        return
    weak = {
        "JWT_SECRET": settings.jwt_secret,
        "TOKEN_ENCRYPTION_KEY": settings.token_encryption_key,
    }
    for name, value in weak.items():
        if "change-me" in value.lower() or len(value) < 32:
            raise RuntimeError(f"{name} must be set to a strong random value in production")
    if settings.yandex_client_id and not settings.yandex_client_secret:
        raise RuntimeError("YANDEX_CLIENT_SECRET must be set when YANDEX_CLIENT_ID is configured in production")

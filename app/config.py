"""Application configuration — loaded from environment / .env file.

All secrets come from environment variables. Nothing is hardcoded.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Management bot (Bot API)
    bot_token: str = ""
    admin_id: int = 0
    extra_admin_ids: str = ""

    # Telegram MTProto (authorized user account)
    telegram_api_id: int = 0
    telegram_api_hash: str = ""
    telegram_phone: str = ""

    # Database
    database_url: str = f"sqlite:///{PROJECT_ROOT / 'telegram_manager.db'}"

    # Encryption secret (Fernet key material)
    session_secret: str = ""

    # Target Midline bot / channel
    target_bot_username: str = "AroxSelfBot"
    target_channel_username: str = "AroxSelf"

    # Self-bot: the authorized private group (invite link or numeric id)
    target_group: str = ""

    # Application
    app_data_dir: Path = PROJECT_ROOT / "data"
    log_level: str = "INFO"
    rate_limit_contacts: int = 30
    rate_limit_commands: int = 60

    # Live audit observation (conservative defaults to avoid Telegram flood limits)
    audit_observe_seconds: float = 8.0
    audit_poll_interval: float = 0.25
    audit_command_delay: float = 3.0
    catalogue_observe_seconds: float = 1.5
    catalogue_poll_interval: float = 0.10
    catalogue_command_delay: float = 0.25
    # Menu callbacks are interactive and normally update within milliseconds.
    # Separate fast timings avoid waiting the full command observation window.
    menu_poll_interval: float = 0.05
    menu_action_timeout: float = 0.40
    menu_action_delay: float = 0.03
    menu_root_timeout: float = 5.0
    # Behavioural verification after a menu capability is enabled.
    menu_feature_observe_seconds: float = 2.0
    menu_feature_tests_enabled: bool = True
    # Optional local deep-learning semantic analyzer. It never bypasses Python
    # safety policy and defaults to loopback-only to keep evidence private.
    semantic_analysis_enabled: bool = False
    semantic_model_provider: str = "ollama"
    semantic_model_url: str = "http://127.0.0.1:11434"
    semantic_model_name: str = ""
    semantic_model_timeout: float = 90.0
    semantic_model_keep_alive: str = "30m"
    semantic_model_num_ctx: int = 8192
    semantic_model_num_predict: int = 800
    semantic_failure_cooldown: float = 60.0
    semantic_confidence_threshold: float = 0.70
    semantic_allow_remote_endpoint: bool = False
    # Optional operator-provided fixtures for reply-based commands.
    audit_fixture_photo: str = ""
    audit_fixture_video: str = ""
    audit_fixture_audio: str = ""
    audit_fixture_voice: str = ""
    audit_fixture_document: str = ""
    audit_fixture_sticker: str = ""

    # Optional internal API
    api_enabled: bool = False
    api_host: str = "0.0.0.0"
    api_port: int = 8080

    @field_validator("admin_id", "telegram_api_id", mode="before")
    @classmethod
    def _parse_optional_integer(cls, v, info):
        # .env.example intentionally has blank placeholders. They must not make
        # harmless commands such as migrate/seed fail during first install.
        if v in ("", None):
            return 0
        try:
            return int(str(v).strip())
        except ValueError as exc:
            env_name = "ADMIN_ID" if info.field_name == "admin_id" else "TELEGRAM_API_ID"
            raise ValueError(f"{env_name} must be a numeric id") from exc

    @property
    def admin_ids(self) -> list[int]:
        ids: list[int] = []
        if self.admin_id:
            ids.append(self.admin_id)
        for raw in self.extra_admin_ids.split(","):
            raw = raw.strip()
            if not raw:
                continue
            try:
                extra = int(raw)
            except ValueError:
                continue
            if extra != self.admin_id:
                ids.append(extra)
        return ids

    @property
    def has_admin(self) -> bool:
        return bool(self.admin_ids)

    @property
    def has_telegram_credentials(self) -> bool:
        return bool(self.telegram_api_id and self.telegram_api_hash and self.telegram_phone)

    @property
    def data_dir(self) -> Path:
        d = Path(self.app_data_dir)
        if not d.is_absolute():
            d = PROJECT_ROOT / d
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def session_path(self) -> Path:
        return self.data_dir / "auth_session.session"


@lru_cache
def get_settings() -> Settings:
    return Settings()

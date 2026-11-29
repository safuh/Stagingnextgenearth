"""Typed, environment-driven application configuration."""

from enum import StrEnum
from functools import lru_cache

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"


class DeploymentStage(StrEnum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Runtime configuration with explicit development/test/production profiles.

    Environment variables are the final override layer. The ``environment`` field
    selects the profile defaults, while explicit values always win.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        case_sensitive=False,
        extra="ignore",
        validate_default=True,
    )

    app_name: str = Field(default="Stagingnextgenearth", min_length=1)
    app_version: str = "0.1.0"
    environment: Environment = Environment.DEVELOPMENT
    deployment_stage: DeploymentStage = DeploymentStage.DEVELOPMENT
    climate_demo_seed_enabled: bool = False
    climate_ingestion_queue_enabled: bool = False
    learning_demo_seed_enabled: bool = False
    public_registration_enabled: bool | None = None
    debug: bool = False
    api_prefix: str = "/api"
    public_base_url: AnyHttpUrl = AnyHttpUrl("https://nextgenforearth.org")
    database_url: str = "sqlite+aiosqlite:///./backbone.db"
    database_echo: bool = False
    database_pool_size: int = Field(default=5, ge=1)
    database_max_overflow: int = Field(default=10, ge=0)
    database_pool_pre_ping: bool = True
    jwt_secret_key: SecretStr | None = Field(default=None, min_length=32)
    access_token_minutes: int = Field(default=15, ge=1, le=60)
    refresh_token_days: int = Field(default=14, ge=1, le=90)
    auth_rate_limit_requests: int = Field(default=30, ge=1, le=10000)
    auth_rate_limit_window_seconds: int = Field(default=60, ge=1, le=3600)
    smtp_host: str | None = None
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None
    smtp_sender: str | None = None
    smtp_starttls: bool = True
    smtp_timeout_seconds: float = Field(default=15, gt=0, le=120)
    google_oidc_client_id: str | None = None
    google_oidc_client_secret: SecretStr | None = None
    google_oidc_redirect_uri: AnyHttpUrl | None = None
    cdsapi_url: AnyHttpUrl = AnyHttpUrl("https://cds.climate.copernicus.eu/api")
    cdsapi_key: SecretStr | None = None
    identity_action_token_minutes: int = Field(default=30, ge=5, le=1440)
    identity_manual_invitation_links_enabled: bool = False
    public_climate_rate_limit_requests: int = Field(default=60, ge=1, le=10000)
    public_climate_rate_limit_window_seconds: int = Field(default=60, ge=1, le=3600)
    log_level: str = "INFO"
    log_json: bool = False
    object_storage_enabled: bool = False
    object_storage_bucket: str | None = None
    object_storage_region: str = "af-south-1"
    object_storage_endpoint_url: str | None = None
    object_storage_access_key_id: SecretStr | None = None
    object_storage_secret_access_key: SecretStr | None = None
    malware_scanning_enabled: bool = False
    odk_encryption_key: SecretStr | None = None
    odk_tls_verify: bool = True
    clamav_host: str | None = None
    clamav_port: int = Field(default=3310, ge=1, le=65535)
    clamav_timeout_seconds: float = Field(default=30, gt=0, le=300)
    cors_origins: list[str] = Field(default_factory=list)
    cors_allow_credentials: bool = False
    cors_allow_methods: list[str] = Field(
        default_factory=lambda: [
            "GET",
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
            "OPTIONS",
        ]
    )
    cors_allow_headers: list[str] = Field(
        default_factory=lambda: ["Authorization", "Content-Type", "X-Request-ID"]
    )

    @property
    def public_registration_allowed(self) -> bool:
        """Keep open registration available in development, but closed in production."""
        if self.public_registration_enabled is not None:
            return self.public_registration_enabled
        return self.environment is not Environment.PRODUCTION

    @property
    def learning_demo_seed_allowed(self) -> bool:
        """Allow synthetic learner fixtures only in local or explicitly enabled staging."""
        return self.learning_demo_seed_enabled and (
            self.deployment_stage is DeploymentStage.STAGING
            or (
                self.deployment_stage is DeploymentStage.DEVELOPMENT
                and self.environment is not Environment.PRODUCTION
            )
        )

    @property
    def climate_demo_publication_allowed(self) -> bool:
        """Allow fixtures only in an explicitly enabled staging or local demo stage."""
        return self.climate_demo_seed_enabled and (
            self.deployment_stage is DeploymentStage.STAGING
            or (
                self.deployment_stage is DeploymentStage.DEVELOPMENT
                and self.environment is not Environment.PRODUCTION
            )
        )

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_postgres_url(cls, value: object) -> object:
        """Accept Render's standard Postgres URL and adapt it to asyncpg."""
        if isinstance(value, str):
            if value.startswith("postgres://"):
                return "postgresql+asyncpg://" + value.removeprefix("postgres://")
            if value.startswith("postgresql://"):
                return "postgresql+asyncpg://" + value.removeprefix("postgresql://")
        return value

    @model_validator(mode="after")
    def validate_profile(self) -> "Settings":
        if self.environment is Environment.PRODUCTION:
            if not self.odk_tls_verify:
                raise ValueError("ODK_TLS_VERIFY must remain true in production")
            if self.debug:
                raise ValueError("debug must be false in production")
            if not self.database_url.startswith("postgresql+asyncpg://"):
                raise ValueError("production requires a PostgreSQL asyncpg DATABASE_URL")
            self.log_json = True
            if self.public_base_url.scheme != "https":
                raise ValueError("production PUBLIC_BASE_URL must use HTTPS")
            if self.jwt_secret_key is None or len(self.jwt_secret_key.get_secret_value()) < 32:
                raise ValueError("production requires JWT_SECRET_KEY with at least 32 characters")
        if (
            self.identity_manual_invitation_links_enabled
            and self.deployment_stage != DeploymentStage.STAGING
        ):
            raise ValueError("Manual invitation links may only be enabled in staging")
        smtp_required = (self.smtp_password, self.smtp_sender)
        if self.smtp_host and any(value is None for value in smtp_required):
            raise ValueError("SMTP_PASSWORD and SMTP_SENDER are required with SMTP_HOST")
        if (
            any(value is not None for value in (self.smtp_username, *smtp_required))
            and not self.smtp_host
        ):
            raise ValueError("SMTP_HOST is required when SMTP credentials or sender are configured")
        if (self.google_oidc_client_id is None) != (self.google_oidc_client_secret is None):
            raise ValueError("Google OIDC client ID and secret must be configured together")
        if self.google_oidc_client_id and self.google_oidc_redirect_uri is None:
            raise ValueError("GOOGLE_OIDC_REDIRECT_URI is required when Google OIDC is enabled")
        if self.cdsapi_key is not None and not self.cdsapi_key.get_secret_value().strip():
            raise ValueError("CDSAPI_KEY must not be blank")
        if self.object_storage_enabled and not self.object_storage_bucket:
            raise ValueError("OBJECT_STORAGE_BUCKET is required when object storage is enabled")
        if self.object_storage_enabled and (
            self.object_storage_access_key_id is None
            or self.object_storage_secret_access_key is None
        ):
            raise ValueError("S3-compatible storage requires explicit access credentials")
        if self.malware_scanning_enabled and not self.object_storage_enabled:
            raise ValueError("Malware scanning requires object storage to be enabled")
        if self.malware_scanning_enabled and not self.clamav_host:
            raise ValueError("CLAMAV_HOST is required when malware scanning is enabled")
        if self.environment is Environment.TEST:
            self.debug = False
        return self

    @classmethod
    def for_profile(cls, profile: Environment | str) -> "Settings":
        """Build deterministic settings for tests, local development, or production."""
        environment = Environment(profile)
        if environment is Environment.TEST:
            return cls(
                environment=environment,
                database_url="sqlite+aiosqlite:///:memory:",
                log_json=False,
            )
        if environment is Environment.PRODUCTION:
            return cls(
                environment=environment,
                database_url="postgresql+asyncpg://backbone:backbone@localhost:5432/backbone",
                log_json=True,
            )
        return cls(environment=environment)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings object."""
    return Settings()

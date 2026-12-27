from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # MinIO / Object Storage
    minio_endpoint: str
    minio_access_key: str
    minio_secret_key: str

    # AWS Configuration
    aws_region: str = "us-east-1"

    # AI/ML Models
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    embedder_model: str = "BAAI/bge-small-en-v1.5"
    fastembed_cache_dir: str = "/opt/apfa/models"

    # Cross-encoder reranker (Sprint 4)
    reranker_enabled: bool = False
    reranker_model: str = "BAAI/bge-reranker-base"
    reranker_top_n: int = 20
    faiss_fetch_k: int = 50

    delta_table_path: str = "s3://customer-data-lakehouse/customers"

    # Logging
    log_level: str = "INFO"
    debug: bool = False

    # Database (PostgreSQL via SQLAlchemy)
    database_url: str = "postgresql://postgres:password@postgres:5432/apfa"

    # Redis (for cache + pub/sub). Default uses Docker hostname "redis" to
    # match docker-compose service name. Local dev without Docker can override
    # via REDIS_URL env var.
    redis_url: str = "redis://redis:6379"

    # API Security
    # api_key: user-facing API key for the /generate-advice endpoint (X-API-Key header).
    # NOT used for pipeline auth. Pipeline keys are machine-to-machine tokens
    # stored in the api_keys database table with format apfa_pipe_<token>.
    # Pipeline keys are generated via: python -m app.scripts.generate_pipeline_key
    api_key: str
    bcrypt_rounds: int = 12

    # Pipeline rate limiting (separate bucket from user traffic)
    pipeline_rate_limit_burst: int = 60      # max burst tokens
    pipeline_rate_limit_refill: float = 5.0  # tokens/sec (300/min steady state)
    pipeline_max_payload_mb: int = 10        # max ingest payload size

    # Password for the admin account that is created when the users table is
    # empty. Not read again after that. See app/startup_checks.py.
    admin_initial_password: str = ""

    # JWT Authentication
    jwt_secret: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    refresh_token_grace_window_seconds: int = 10  # Multi-tab race safety (CoWork)
    absolute_session_max_days: int = 90  # Revoke family regardless of rotation (CoWork #5)

    # CSRF Protection
    csrf_secret: str = "your-csrf-secret-change-in-production"
    csrf_token_expire_hours: int = 24

    # Cookie Configuration — host-only cookies (no domain= passed to set_cookie)
    # Defaults True (production-safe). Override to False in dev .env over HTTP.
    cookie_secure: bool = True
    cookie_samesite: str = "strict"  # strict, lax, or none

    # AWS Cognito (for future migration)
    cognito_user_pool_id: str = "us-east-1_xxxxxxx"  # Placeholder
    cognito_client_id: str = "xxxxxxxxxxxxxxxxxxxxxxxxxx"  # Placeholder
    cognito_domain: str = (
        "https://your-cognito-domain.auth.us-east-1.amazoncognito.com"  # Placeholder
    )

    # Email Configuration (for verification emails)
    email_from: str = "noreply@apfa.io"
    email_verification_url: str = "http://localhost:3000/verify"
    resend_api_key: str = ""
    email_verification_expiry_hours: int = 24

    # Document Upload Configuration
    s3_bucket_name: str = "apfa-documents"
    allowed_document_types: List[str] = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
    ]
    max_file_size_mb: int = 50

    # Celery Configuration (defaults use Docker hostname "redis" to match
    # docker-compose service name)
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/1"

    # Stripe Billing Configuration
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_pro_monthly: str = ""
    stripe_price_enterprise_monthly: str = ""

    # Frontend URL (for Stripe checkout redirect URLs)
    frontend_url: str = "http://localhost:3000"

    # --- Data Pipeline Connectors ---

    # Google Drive connector (service account, read-only, single shared folder)
    google_drive_credentials_path: str = ""  # Set via env var; file mounted at /opt/apfa/credentials/gdrive-sa.json
    google_drive_folder_ids: List[str] = []  # Default folders to sync

    # Finnhub market data connector
    finnhub_api_key: str = ""
    finnhub_default_tickers: List[str] = ["SPY", "QQQ", "DIA", "TLT"]

    # Perplexity research connector
    # Get API key from https://perplexity.ai/settings/api
    # Add to .env: PERPLEXITY_API_KEY=pplx-xxxxxxxx
    perplexity_api_key: str = ""
    perplexity_model: str = "sonar-pro"  # or "sonar" for cheaper
    perplexity_dry_run: bool = True  # True = log only, don't write to corpus. Flip to False after verifying output.

    # Perplexity real-time augmentation (Phase 3)
    perplexity_realtime_enabled: bool = False  # Enable live Perplexity queries at advisor request time
    perplexity_confidence_threshold: float = 0.85  # FAISS avg cosine above this = skip Perplexity. 0.85 = very confident, most queries trigger Perplexity for freshness.
    perplexity_realtime_timeout: float = 5.0  # seconds — fallback to FAISS-only if slower

    # YouTube transcript connector
    youtube_transcript_clean: bool = True  # LLM-clean auto-captions

    # FAISS rebuild signaling
    faiss_auto_rebuild: bool = True
    faiss_rebuild_interval_minutes: int = 30

    # --- Chunking Parameters ---
    chunk_target_tokens: int = 128
    chunk_overlap_pct: float = 0.20
    chunk_transcript_window_sec: float = 60.0
    chunk_transcript_overlap_sec: float = 10.0
    chunk_spreadsheet_max_rows: int = 20

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

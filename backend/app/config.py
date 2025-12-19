from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    CILOGON_CLIENT_ID: str
    CILOGON_CLIENT_SECRET: str
    CILOGON_REDIRECT_URI: str
    OIDC_ISSUER: str = "https://cilogon.org"
    FRONTEND_ORIGIN: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    SLURMRESTD_URL: str
    SLURMRESTD_VERSION: str = "v0.0.40"
    SLURM_JWT_KEY: str = "slurm-jwt-secret" # In real prod, this is the signing key shared with slurm
    MOCK_SLURM: bool = False

    class Config:
        env_file = ".env"

settings = Settings()

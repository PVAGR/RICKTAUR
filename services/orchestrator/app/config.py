from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173"
    admin_api_key: str = "change-me"

    memory_backend: str = "sqlite"
    memory_sqlite_path: str = "/data/rick_taur_os.sqlite3"
    memory_gateway_url: str = ""
    memory_gateway_api_key: str = ""

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"

    github_token: str = ""
    github_repos: str = ""

    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def github_repo_list(self) -> list[str]:
        return [repo.strip() for repo in self.github_repos.split(",") if repo.strip()]


settings = Settings()

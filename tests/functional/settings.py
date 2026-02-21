from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class TestSettings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file='/tests/functional/.env',
        env_file_encoding='utf-8'
    )

    es_host: str = Field(
        'http://127.0.0.1:9200',
        validation_alias='ELASTIC_HOST'
    )
    es_id_field: str = Field(
        'id',
        validation_alias='ELASTIC_ID_FIELD'
    )
    redis_host: str = Field(
        '127.0.0.1',
        validation_alias='REDIS_HOST'
    )
    service_url: str = Field(
        'http://127.0.0.1:8000',
        validation_alias='SERVICE_URL'
    )


test_settings = TestSettings()

import pytest_asyncio
import aiohttp
import redis.asyncio as redis

from elasticsearch import AsyncElasticsearch
from elasticsearch.helpers import async_bulk
from .settings import test_settings


@pytest_asyncio.fixture(name='es_client', scope='session')
async def es_client():
    """Фикстура для создания клиента Elasticsearch"""
    es_client = AsyncElasticsearch(
        hosts=test_settings.es_host,
        verify_certs=False
    )
    yield es_client
    await es_client.close()


@pytest_asyncio.fixture(scope="session")
async def redis_client():
    """Клиент Redis."""
    client = redis.Redis(
        host=test_settings.redis_host,
        port=6379,
        decode_responses=True
    )
    yield client
    await client.aclose()


@pytest_asyncio.fixture(name='es_write_data')
async def es_write_data():
    """Фикстура для записи данных в Elasticsearch"""
    async def inner(data: list[dict], index: str, mapping: dict):
        es_client = AsyncElasticsearch(
            hosts=test_settings.es_host,
            verify_certs=False
        )
        if await es_client.indices.exists(index=index):
            await es_client.indices.delete(index=index)
        await es_client.indices.create(
            index=index,
            **mapping
        )

        updated, errors = await async_bulk(
            client=es_client,
            actions=data,
            refresh=True
        )

        await es_client.close()

        if errors:
            raise Exception('Ошибка записи данных в Elasticsearch')
    return inner


@pytest_asyncio.fixture(name='http_session', scope='session')
async def http_session():
    """HTTP сессия для запросов к API."""
    session = aiohttp.ClientSession()
    yield session
    await session.close()


@pytest_asyncio.fixture(name='make_get_request', scope='session')
async def make_get_request(http_session):
    """Фикстура для выполнения GET запроса к API"""
    async def inner(url: str, query_data: dict = None):
        params = query_data or {}
        async with http_session.get(url, params=params) as response:
            body = await response.json()
            status = response.status
            return body, status

    return inner

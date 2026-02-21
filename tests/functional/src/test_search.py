import json

import pytest
from http import HTTPStatus

from ..settings import test_settings
from ..testdata.es_mapping import MOVIES_MAPPING
from ..utils.helpers import generate_es_data, generate_movies_bulk_query


class TestSearch:
    @pytest.mark.asyncio(loop_scope="session")
    @pytest.mark.parametrize(
        'query_data, expected_answer',
        [
            (
                {'query': 'The Star', 'page_number': 1, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 50}
            ),
            (
                {'query': 'The Star', 'page_number': 2, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 10}
            ),
            (
                {'query': 'The Star', 'page_number': 3, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 0}
            ),
            (
                {'query': '11', 'page_number': 1, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 1}
            ),
            (
                {'query': '999', 'page_number': 1, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 0}
            ),
            (
                {'query': 'The Star', 'page_number': 1, 'page_size': 100},
                {'status': HTTPStatus.OK, 'length': 60}
            ),
            (
                {'query': '', 'page_number': 1, 'page_size': 50},
                {'status': HTTPStatus.UNPROCESSABLE_ENTITY, 'length': 1}
            ),
            (
                {'query': '', 'page_number': 0, 'page_size': 50},
                {'status': HTTPStatus.UNPROCESSABLE_ENTITY, 'length': 1}
            ),
            (
                {'query': '', 'page_number': 0, 'page_size': 101},
                {'status': HTTPStatus.UNPROCESSABLE_ENTITY, 'length': 1}
            ),
            (
                {},
                {'status': HTTPStatus.UNPROCESSABLE_ENTITY, 'length': 1}
            )
        ]
    )
    async def test_search_movies(self, es_write_data, make_get_request,
                                 query_data, expected_answer):
        # 1. Генерируем данные для ES
        es_data = generate_es_data()
        movies_bulk_query = generate_movies_bulk_query(es_data)

        # 2. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'movies', MOVIES_MAPPING)

        # 3. Запрашиваем данные из ES по API
        url = f'{test_settings.service_url}/api/v1/film/search'
        body, status = await make_get_request(url, query_data)

        # 4. Проверяем ответ
        assert status == expected_answer.get('status')
        assert len(body) == expected_answer.get('length')

    @pytest.mark.asyncio(loop_scope="session")
    async def test_search_cache(
        self, es_write_data, http_session, make_get_request, redis_client
    ):
        # 1. Очищаем Redis
        await redis_client.flushall()

        # 2. Генерируем данные для ES
        es_data = generate_es_data(count=1, title='Redis Cache Test')
        movies_bulk_query = generate_movies_bulk_query(es_data)

        # 3. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'movies', MOVIES_MAPPING)

        # 4. Запрашиваем данные из ES для создания кэша
        url = f'{test_settings.service_url}/api/v1/film/search'
        query = {'query': 'Cache', 'page_number': 1, 'page_size': 50}
        await make_get_request(url, query)

        # 5. Меняем данные в Redis
        cache_key = "search_films:Cache:page_1:size_50"
        await redis_client.set(
            cache_key,
            json.dumps([{"uuid": "d8c7bef8-6ed1-4354-8ea1-63eb875a3719",
                         "title": "Redis Cache Test 1",
                         "imdb_rating": 10.0}]))

        # 6. В новом реквесте должны получить измененные данные
        body, status = await make_get_request(url, query)

        # 7. Проверяем что данные из Redis были использованы
        assert status == HTTPStatus.OK
        assert len(body) == 1
        assert body[0].get('title') == 'Redis Cache Test 1'
        assert body[0].get('imdb_rating') == 10.0

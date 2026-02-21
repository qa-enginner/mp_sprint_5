import json

import pytest
from http import HTTPStatus

from ..settings import test_settings
from ..testdata.es_mapping import MOVIES_MAPPING
from ..utils.helpers import generate_es_data, generate_movies_bulk_query


class TestFilms:
    @pytest.mark.asyncio(loop_scope="session")
    @pytest.mark.parametrize(
        'query_data, expected_answer',
        [
            (
                {'page_number': 1, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 50}
            ),
            (
                {'page_number': 2, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 10}
            ),
            (
                {'page_number': 3, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 0}
            ),
            (
                {'page_number': 1, 'page_size': 100},
                {'status': HTTPStatus.OK, 'length': 60}
            ),
            (
                {'page_number': 0, 'page_size': 50},
                {'status': HTTPStatus.UNPROCESSABLE_ENTITY, 'length': 1}
            ),
            (
                {'page_number': 1, 'page_size': 101},
                {'status': HTTPStatus.UNPROCESSABLE_ENTITY, 'length': 1}
            ),
            (
                {'page_number': 1, 'page_size': 0},
                {'status': HTTPStatus.UNPROCESSABLE_ENTITY, 'length': 1}
            )
        ]
    )
    async def test_get_films_list(self, es_write_data, make_get_request,
                                  query_data, expected_answer):
        # 1. Генерируем данные для ES
        es_data = generate_es_data()
        movies_bulk_query = generate_movies_bulk_query(es_data)

        # 2. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'movies', MOVIES_MAPPING)

        # 3. Запрашиваем данные из ES по API
        url = f'{test_settings.service_url}/api/v1/film'
        body, status = await make_get_request(url, query_data)

        # 4. Проверяем ответ
        assert status == expected_answer.get('status')
        assert len(body) == expected_answer.get('length')

    # @pytest.mark.skip
    @pytest.mark.asyncio(loop_scope="session")
    @pytest.mark.parametrize(
        'query_data, expected_answer',
        [
            (
                {'sort': 'imdb_rating', 'page_number': 1, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 50}
            ),
            (
                {'sort': '-imdb_rating', 'page_number': 1, 'page_size': 50},
                {'status': HTTPStatus.OK, 'length': 50}
            )
        ]
    )
    async def test_get_films_sorted_list(self, es_write_data, make_get_request,
                                         query_data, expected_answer):
        # 1. Генерируем данные для ES
        es_data = generate_es_data()
        movies_bulk_query = generate_movies_bulk_query(es_data)

        # 2. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'movies', MOVIES_MAPPING)

        # 3. Запрашиваем данные из ES по API
        url = f'{test_settings.service_url}/api/v1/film'
        body, status = await make_get_request(url, query_data)

        # 4. Проверяем ответ
        assert status == expected_answer.get('status')
        assert len(body) == expected_answer.get('length')

        # 5. Проверяем сортировку
        if query_data.get('sort') == 'imdb_rating':
            ratings = [film['imdb_rating'] for film in body]
            assert ratings == sorted(ratings)
        elif query_data.get('sort') == '-imdb_rating':
            ratings = [film['imdb_rating'] for film in body]
            assert ratings == sorted(ratings, reverse=True)

    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_film_by_id(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        es_data = generate_es_data(count=1)
        movies_bulk_query = generate_movies_bulk_query(es_data)
        film_id = es_data[0]['id']

        # 2. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'movies', MOVIES_MAPPING)

        # 3. Запрашиваем данные из ES по API
        url = f'{test_settings.service_url}/api/v1/film/{film_id}'
        body, status = await make_get_request(url)

        # 4. Проверяем ответ
        assert status == HTTPStatus.OK
        assert body.get('uuid') == film_id
        assert body.get('title') == es_data[0]['title']

    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_film_by_wrong_id(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        es_data = generate_es_data(count=1)
        movies_bulk_query = generate_movies_bulk_query(es_data)

        # 2. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'movies', MOVIES_MAPPING)

        # 3. Запрашиваем данные из ES по API с неправильным ID
        wrong_id = '00000000-0000-0000-0000-000000000000'
        url = f'{test_settings.service_url}/api/v1/film/{wrong_id}'
        body, status = await make_get_request(url)

        # 4. Проверяем ответ
        assert status == HTTPStatus.NOT_FOUND

import pytest
from http import HTTPStatus

from ..settings import test_settings
from ..testdata.es_mapping import PERSON_MAPPING
from ..utils.helpers import generate_es_data, generate_movies_bulk_query


class TestPersons:
    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_person_by_id(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        es_data = generate_es_data(count=1, data_type="person")
        person_bulk_query = generate_movies_bulk_query(es_data, 'persons')
        person_id = es_data[0]['id']

        # 2. Загружаем данные в ES
        await es_write_data(person_bulk_query, 'persons', PERSON_MAPPING)

        # 3. Запрашиваем данные из ES по API
        url = f'{test_settings.service_url}/api/v1/person/{person_id}'
        body, status = await make_get_request(url)

        # 4. Проверяем ответ
        assert status == HTTPStatus.OK
        assert body.get('uuid') == person_id
        assert body.get('full_name') == es_data[0]['full_name']

    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_person_by_wrong_id(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        es_data = generate_es_data(count=1, data_type="person")
        person_bulk_query = generate_movies_bulk_query(es_data, 'persons')

        # 2. Загружаем данные в ES
        await es_write_data(person_bulk_query, 'persons', PERSON_MAPPING)

        # 3. Запрашиваем данные из ES по API с неправильным ID
        wrong_id = '00000000-0000-0000-0000-000000000000'
        url = f'{test_settings.service_url}/api/v1/person/{wrong_id}'
        body, status = await make_get_request(url)

        # 4. Проверяем ответ
        assert status == HTTPStatus.NOT_FOUND

    @pytest.mark.asyncio(loop_scope="session")
    async def test_search_persons(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        es_data = generate_es_data(count=5, data_type="person", title="John")
        person_bulk_query = generate_movies_bulk_query(es_data, 'persons')

        # 2. Загружаем данные в ES
        await es_write_data(person_bulk_query, 'persons', PERSON_MAPPING)

        # 3. Запрашиваем данные из ES по API
        url = f'{test_settings.service_url}/api/v1/person/search'
        query_data = {'query': 'John', 'page': 1, 'size': 5}
        body, status = await make_get_request(url, query_data)

        # 4. Проверяем ответ
        assert status == HTTPStatus.OK
        assert len(body) == 5

    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_person_films(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        person_data = generate_es_data(count=1, data_type="person")
        person_bulk_query = generate_movies_bulk_query(person_data, 'persons')
        person_id = person_data[0]['id']

        # 2. Загружаем данные в ES
        await es_write_data(person_bulk_query, 'persons', PERSON_MAPPING)

        # 3. Запрашиваем данные из ES по API
        url = f'{test_settings.service_url}/api/v1/person/{person_id}/film'
        body, status = await make_get_request(url)

        # 4. Проверяем ответ
        # Персона без фильмов должна вернуть 404
        assert status == HTTPStatus.NOT_FOUND

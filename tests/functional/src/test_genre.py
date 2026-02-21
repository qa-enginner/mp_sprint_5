import pytest
from http import HTTPStatus

from ..settings import test_settings
from ..testdata.es_mapping import GENRE_MAPPING
from ..utils.helpers import generate_es_data, generate_movies_bulk_query


class TestGenre:
    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_genres_list(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        es_data = generate_es_data(data_type="genre")
        movies_bulk_query = generate_movies_bulk_query(es_data, 'genre')

        # 2. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'genre', GENRE_MAPPING)

        # 3. Запрашиваем список жанров из API
        url = f'{test_settings.service_url}/api/v1/genre/'
        body, status = await make_get_request(url)
        
        # 4. Выводим информацию для отладки
        print(f"Status: {status}")
        print(f"Body length: {len(body)}")
        if len(body) > 0:
            print(f"First item: {body[0]}")

        # 4. Проверяем ответ
        assert status == HTTPStatus.OK
        assert len(body) > 0
        assert 'uuid' in body[0]
        assert 'name' in body[0]

    @pytest.mark.asyncio(loop_scope="session")
    async def test_get_genre_details(self, es_write_data, make_get_request):
        # 1. Генерируем данные для ES
        es_data = generate_es_data(count=1, title='Test Genre',
                                   data_type="genre")
        movies_bulk_query = generate_movies_bulk_query(es_data, 'genre')

        # 2. Загружаем данные в ES
        await es_write_data(movies_bulk_query, 'genre', GENRE_MAPPING)

        # 3. Получаем ID жанра
        genre_id = es_data[0]['id']

        # 4. Запрашиваем данные о жанре по ID
        url = f'{test_settings.service_url}/api/v1/genre/{genre_id}'
        body, status = await make_get_request(url)

        # 5. Проверяем ответ
        assert status == HTTPStatus.OK
        assert body.get('uuid') == genre_id
        assert body.get('name') == 'Test Genre 0'
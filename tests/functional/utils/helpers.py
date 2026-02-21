import uuid
from typing import List, Dict

from ..testdata.es_data import DATA_MOVIES, DATA_PERSON, DATA_GENRE


def generate_es_data(count: int = 60, title: str = "The Star",
                   data_type: str = "movie") -> List[Dict]:
    """
    Генерирует данные для Elasticsearch.

    Args:
        count: Количество записей для генерации
        title: Префикс для названия
        data_type: Тип данных для генерации ("movie", "person", "genre")

    Returns:
        Список словарей с данными для ES
    """
    es_data = []
    
    if data_type == "movie":
        for i in range(count):
            movie_data = DATA_MOVIES.copy()
            movie_data['id'] = str(uuid.uuid4())  # Делаем уникальные ID
            movie_data['title'] = f"{title} {i}"  # Делаем уникальные названия
            es_data.append(movie_data)
    elif data_type == "person":
        for i in range(count):
            person_data = DATA_PERSON.copy()
            person_data['id'] = str(uuid.uuid4())  # Делаем уникальные ID
            person_data['full_name'] = f"{title} {i}"  # Уникальные имена
            es_data.append(person_data)
    elif data_type == "genre":
        for i in range(count):
            genre_data = DATA_GENRE.copy()
            genre_data['id'] = str(uuid.uuid4())  # Делаем уникальные ID
            genre_data['name'] = f"{title} {i}"  # Делаем уникальные названия
            es_data.append(genre_data)
    
    return es_data


def generate_movies_bulk_query(es_data: List[Dict],
                             index: str = 'movies') -> List[Dict]:
    """
    Генерирует bulk запрос для Elasticsearch.

    Args:
        es_data: Данные для ES
        index: Название индекса

    Returns:
        Список словарей для bulk запроса
    """
    movies_bulk_query = []
    for row in es_data:
        data = {'_index': index, '_id': row['id']}
        data.update({'_source': row})
        movies_bulk_query.append(data)
    
    return movies_bulk_query

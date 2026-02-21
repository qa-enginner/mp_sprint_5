### **Для запуска тестов:**

Разархивировать архив:
```
tar -xvf mp_sprint_5.tar.gz
```
```
cd mp_sprint_5/tests/functional
```

Создать файл .env:
```
mv .env.example .env
```

Развернуть и запустить тесты в контейнерах:
```
docker-compose up --build
```
# mineev-site

Django-сайт преподавателя физической культуры.

## Быстрый запуск

Клонировать проект:

```bash
git clone https://github.com/JoikoJoiko/mineev-site-.git
cd mineev-site-
```

Создать виртуальное окружение.

Windows:

```bash
py -m venv venv
venv\Scripts\activate
```

Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

Установить зависимости:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Создать файл `.env` в корне проекта:

```env
SECRET_KEY=local-dev-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
ADMIN_ALLOWED_USERNAME=
```

Применить миграции:

```bash
python manage.py migrate
```

Создать администратора:

```bash
python manage.py createsuperuser
```

Запустить проект:

```bash
python manage.py runserver
```

Сайт:

```text
http://127.0.0.1:8000/
```

Админка:

```text
http://127.0.0.1:8000/admin/
```

## Полезные команды

Проверка проекта:

```bash
python manage.py check
```

Создать миграции после изменения моделей:

```bash
python manage.py makemigrations
python manage.py migrate
```

## Важно

В репозиторий не добавлять:

* `venv/`
* `.env`
* `db.sqlite3`
* `media/`
* `staticfiles/`

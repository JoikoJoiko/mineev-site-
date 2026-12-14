# mineev-site

Django-сайт преподавателя физической культуры с админкой, материалами, PDF-просмотром ГТО и автоматическим импортом новостей из VK.

Репозиторий: https://github.com/JoikoJoiko/mineev-site-

## Быстрый запуск локально

```bash
git clone https://github.com/JoikoJoiko/mineev-site-.git
cd mineev-site-
```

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

Создать `.env` в корне проекта:

```env
SECRET_KEY=replace-me
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
ADMIN_ALLOWED_USERNAME=

VK_SERVICE_TOKEN=
VK_OWNER_ID=-188620067
VK_API_VERSION=5.199
VK_POSTS_COUNT=20
```

Применить миграции и создать администратора:

```bash
python manage.py migrate
python manage.py createsuperuser
```

Запустить сайт:

```bash
python manage.py runserver
```

Сайт: http://127.0.0.1:8000/

Админка: http://127.0.0.1:8000/admin/

## Как работает контент

- Основные разделы сайта редактируются в админке в порядке расположения на странице.
- Фото преподавателя обрезается прямо в форме профиля.
- Новости вручную не добавляются: они импортируются из VK.
- ГТО открывается в интерактивном PDF-просмотрщике.
- Расписание, ресурсы и ГТО автоматически сворачиваются, если элементов становится много.

## VK-новости

Используется сервисный ключ приложения VK, не пользовательский access token.

Переменные окружения:

```env
VK_SERVICE_TOKEN=service-token
VK_OWNER_ID=-188620067
VK_API_VERSION=5.199
VK_POSTS_COUNT=20
```

Ручной запуск импорта:

```bash
python manage.py sync_vk_news
```

На сайте импорт пробует обновиться не чаще одного раза в час. Показываются только последние 5 новостей. Старые импортированные VK-новости удаляются, история не хранится.

Логи VK API:

```text
logs/vk_news.log
```

Если VK вернул ошибку, сайт не падает. В лог пишутся `error_code` и `error_msg`.

## Проверки

```bash
python manage.py check
python manage.py test
```

## Публичные материалы для чистой установки

В [deploy](deploy/) лежит снимок профиля, клуба, видео, расписания, документов и ГТО. Это 29 записей и 30 файлов. Изменения в админке не обновляют снимок. Учетные записи, настройки сайта, контакты и новости в него не входят.

Только для новой базы после `migrate`, до заполнения сайта, из корня проекта:

```bash
python -c "import shutil; shutil.copytree('deploy/media', 'media', dirs_exist_ok=True)"
python manage.py loaddata deploy/content.json
```

Создайте администратора, заполните настройки и контакты, запустите импорт VK. Не совмещайте с восстановлением архива SQLite: совпадающие записи и файлы могут перезаписаться. Для переноса действующего сайта используйте приватный архив ниже.

## Экспорт сайта вместе с базой и файлами

Проект использует SQLite. База `db.sqlite3` и папка `media/` не коммитятся в git, поэтому для переноса текущего наполненного сайта используйте отдельный архив.

Создать архив:

```bash
python manage.py export_deploy_bundle
```

По умолчанию команда создаст файл вида:

```text
backups/deploy-bundle-YYYYmmdd-HHMMSS.zip
```

В архив входят:

- `db.sqlite3`
- вся папка `media/`

В архив не входит `.env`, потому что там секреты и VK-токен.

## Деплой на другой хостинг

Общий цикл для VPS, виртуального хостинга с Python или аналогичной площадки:

1. Подготовить сервер с Python 3.14+.
2. Склонировать репозиторий:

```bash
git clone https://github.com/JoikoJoiko/mineev-site-.git
cd mineev-site-
```

3. Создать виртуальное окружение и установить зависимости:

```bash
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

4. Создать production `.env`:

```env
SECRET_KEY=long-random-production-secret
DEBUG=False
ALLOWED_HOSTS=example.com,www.example.com
ADMIN_ALLOWED_USERNAME=

VK_SERVICE_TOKEN=service-token
VK_OWNER_ID=-188620067
VK_API_VERSION=5.199
VK_POSTS_COUNT=20
```

5. Если переносится уже наполненный сайт, скопировать zip-архив из `export_deploy_bundle` на сервер и распаковать его в корень проекта:

```bash
unzip deploy-bundle-YYYYmmdd-HHMMSS.zip
```

После распаковки в корне должен появиться `db.sqlite3`, а пользовательские файлы должны лежать в `media/`.

6. Применить миграции:

```bash
python manage.py migrate
```

7. Собрать статику:

```bash
python manage.py collectstatic
```

8. Проверить проект:

```bash
python manage.py check
```

9. Настроить запуск через Gunicorn/uWSGI/хостинг-панель. WSGI-модуль:

```text
config.wsgi:application
```

10. Настроить веб-сервер:

- `/static/` должен отдавать папку `staticfiles/`
- `/media/` должен отдавать папку `media/`

11. Проверить админку и импорт VK:

```bash
python manage.py sync_vk_news
```

## Обновление уже развернутого сайта

```bash
git pull
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic
python manage.py check
```

После этого перезапустить приложение на хостинге.

## Что не коммитить

- `.env`
- `db.sqlite3`
- `media/`
- `staticfiles/`
- `logs/`
- `backups/`
- `venv/`

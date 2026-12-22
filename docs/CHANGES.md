# История изменений

Репозиторий: https://github.com/mashyntik2006-spec/flaskr-categories

В публичной истории может быть один итоговый коммит. Ниже — логические этапы относительно examples/tutorial.

## Этап 1. Исходный Flaskr

Скопирован tutorial Flaskr: пакет `flaskr/`, `tests/`, `pyproject.toml`, `LICENSE.txt`.

## Этап 2. Схема БД

В `schema.sql`:

- таблица `category (id, name UNIQUE)`;
- в `post` поле `category_id` (NULL допустим) и FOREIGN KEY на `category`.

## Этап 3. Blueprint категорий

Добавлены:

- `flaskr/category.py` — список, create, rename, delete с проверкой COUNT;
- `flaskr/templates/category/` — index, create, rename;
- регистрация blueprint в `__init__.py`;
- ссылка Categories в `base.html`.

## Этап 4. Интеграция с постами и лентой

- `blog.py`: category_id в create/update, фильтр `?category=` на index;
- шаблоны blog: select категории, бейдж, чипы фильтра;
- стили в `static/style.css`.

## Этап 5. Тесты и документация

- `tests/test_category.py`;
- `TASK.md`, `BASELINE.md`, `TESTING.md`, `docs/CHANGES.md`;
- обновлён `README.md`.

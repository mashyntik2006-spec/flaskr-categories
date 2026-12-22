# Flaskr — Categories module

Sample blog application based on the official [Flask tutorial](https://flask.palletsprojects.com/tutorial/) with an added **categories** module.

## What was added

- **Category directory** (`/category`): create and rename categories.
- **Post ↔ category link** stored in the database (`post.category_id`).
- Category selector in **create** and **edit** post forms.
- Filter by category on the main feed (`/?category=<id>`).
- **Deletion is blocked** while any posts still belong to the category.

## Requirements

- Python 3.9+
- Flask

## Install & run

```bash
# create and activate a virtual environment
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# install the package in editable mode
pip install -e .

# initialize the database (creates tables including category)
flask --app flaskr init-db

# run the development server
flask --app flaskr run --debug
```

Open http://127.0.0.1:5000

## Tests

```bash
pip install '.[test]'
pytest
```

Category-specific tests live in `tests/test_category.py`.

## Project layout (changed / added files)

| File | Change |
|------|--------|
| `flaskr/schema.sql` | Added `category` table; `post.category_id` FK |
| `flaskr/category.py` | **New** — category blueprint (CRUD + safety check) |
| `flaskr/blog.py` | Category filter on index; category in create/update |
| `flaskr/__init__.py` | Register `category` blueprint |
| `flaskr/templates/base.html` | Link to Categories |
| `flaskr/templates/blog/*` | Category select + filter UI |
| `flaskr/templates/category/*` | **New** — category management pages |
| `flaskr/static/style.css` | Styles for filter chips, badges, table |
| `tests/test_category.py` | **New** — automatic tests for the module |

## License

Same as the original Flask tutorial example (see `LICENSE.txt`).

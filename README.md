# HallMeal - RUET Hall Meal Manager

Students of a hall of residence book meals, get a monthly bill and pay it online.
Built for CSE 3206 (Software Engineering Sessional).

## Modules
1. Students - register, list (categories: regular / scholarship / guest)
2. Menu - add and view meals per day (breakfast / lunch / dinner)
3. Booking - book a meal, cancel a future meal
4. Billing and Payment - monthly bill, pay through a gateway
5. Reports - plates to cook per day, billed vs collected per month

## Design patterns
| Pattern | Category | File |
|---|---|---|
| Factory Method | Creational | `app/meals.py` |
| Strategy | Behavioral | `app/pricing.py` |
| Adapter | Structural | `app/payment.py` |

## Run
```
pip install -r requirements.txt
python run.py            # http://127.0.0.1:5000   API docs: /docs
```

## Test
```
pytest tests -q
coverage run --source=app -m pytest tests && coverage report
python tools/cov.py      # stdlib-only coverage (no installs needed)
```

## New tool: OpenAPI / Swagger
`app/openapi.py` describes every endpoint; Swagger UI is served at `/docs`.
`tests/test_api.py::OpenApiContractTest` fails if a route is not documented.

## Git workflow
- Branches: `feature/<module>`, `fix/<topic>`, `docs/<topic>`
- Commits: `test: ...` (red) then `feat: ...` (green) then `refactor: ...`
- Every change goes through a Pull Request into `main`; CI must pass.

## AI use statement
AI assistance (Claude) was used to draft the code, tests and documents.
I reviewed and can explain every part.
# Module: Booking & Cancellation Rules
# Module: Menu & MealFactory

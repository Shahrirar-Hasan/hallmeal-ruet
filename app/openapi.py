"""New tool (self-learned): OpenAPI 3 spec served with Swagger UI at /docs."""
_id = {"name": "{}", "in": "path", "required": True, "schema": {"type": "integer"}}
_q = lambda n: {"name": n, "in": "query", "required": True, "schema": {"type": "string"}}
_ok = {"200": {"description": "OK"}}
_body = lambda: {"required": True, "content": {"application/json": {"schema": {"type": "object"}}}}


def _p(**kw):
    return [dict(_id, name=k) for k in kw]


SPEC = {
    "openapi": "3.0.3",
    "info": {"title": "HallMeal API", "version": "1.0.0",
             "description": "RUET hall meal booking, billing and payment."},
    "paths": {
        "/api/students": {
            "get": {"summary": "List students", "responses": _ok},
            "post": {"summary": "Register a student", "requestBody": _body(),
                     "responses": {"201": {"description": "Created"}, "400": {"description": "Invalid"}}}},
        "/api/menu": {
            "get": {"summary": "Menu of one day", "parameters": [_q("day")], "responses": _ok},
            "post": {"summary": "Add a menu item", "requestBody": _body(),
                     "responses": {"201": {"description": "Created"}, "400": {"description": "Invalid"}}}},
        "/api/bookings": {
            "post": {"summary": "Book a meal", "requestBody": _body(),
                     "responses": {"201": {"description": "Created"}, "400": {"description": "Invalid"}}}},
        "/api/bookings/{booking_id}": {
            "delete": {"summary": "Cancel a future booking", "parameters": _p(booking_id=1),
                       "responses": {"204": {"description": "Cancelled"}, "404": {"description": "Not found"}}}},
        "/api/bills/{student_id}": {
            "get": {"summary": "Monthly bill", "parameters": _p(student_id=1) + [_q("month")], "responses": _ok}},
        "/api/payments": {
            "post": {"summary": "Pay a bill through the gateway", "requestBody": _body(),
                     "responses": {"201": {"description": "Paid"}, "502": {"description": "Gateway failed"}}}},
        "/api/reports/daily": {
            "get": {"summary": "Plates to cook per meal type", "parameters": [_q("day")], "responses": _ok}},
        "/api/reports/monthly": {
            "get": {"summary": "Billed vs collected", "parameters": [_q("month")], "responses": _ok}},
    },
}

DOCS_HTML = """<!doctype html><html><head><title>HallMeal API docs</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css"></head>
<body><div id="ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url:'/openapi.json',dom_id:'#ui'})</script></body></html>"""

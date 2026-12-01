from datetime import date
from app.db import connect

TODAY = date(2026, 12, 1)


def fresh_db():
    return connect(":memory:")


def clock():
    return TODAY

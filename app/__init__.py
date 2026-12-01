from flask import Flask, jsonify, render_template, request
from .db import connect
from .errors import AppError
from .openapi import DOCS_HTML, SPEC
from .payment import BkashAdapter
from .services import (BillingService, BookingService, MenuService,
                       PaymentService, ReportService, StudentService)


def create_app(db_path=":memory:", gateway=None, clock=None):
    app = Flask(__name__)
    db = connect(db_path)
    students, menu = StudentService(db), MenuService(db)
    bookings = BookingService(db, clock) if clock else BookingService(db)
    billing, reports = BillingService(db), ReportService(db)
    payments = PaymentService(db, gateway or BkashAdapter())

    @app.errorhandler(AppError)
    def on_error(err):
        return jsonify(error=str(err)), err.status

    def body():
        return request.get_json(silent=True) or {}

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/docs")
    def docs():
        return DOCS_HTML

    @app.get("/openapi.json")
    def openapi():
        return jsonify(SPEC)

    @app.get("/api/students")
    def list_students():
        return jsonify(students.list())

    @app.post("/api/students")
    def add_student():
        b = body()
        return jsonify(students.add(b.get("name"), b.get("roll"), b.get("category", "regular"))), 201

    @app.get("/api/menu")
    def get_menu():
        return jsonify(menu.list_day(request.args.get("day")))

    @app.post("/api/menu")
    def add_menu():
        b = body()
        return jsonify(menu.add_item(b.get("day"), b.get("meal_type"), b.get("item"), b.get("price"))), 201

    @app.post("/api/bookings")
    def book():
        b = body()
        return jsonify(bookings.book(b.get("student_id"), b.get("menu_id"))), 201

    @app.delete("/api/bookings/<int:booking_id>")
    def cancel(booking_id):
        bookings.cancel(booking_id)
        return "", 204

    @app.get("/api/bills/<int:student_id>")
    def bill(student_id):
        return jsonify(billing.bill(student_id, request.args.get("month")))

    @app.post("/api/payments")
    def pay():
        b = body()
        return jsonify(payments.pay(b.get("student_id"), b.get("month"),
                                    b.get("amount"), b.get("phone"))), 201

    @app.get("/api/reports/daily")
    def daily():
        return jsonify(reports.daily_counts(request.args.get("day")))

    @app.get("/api/reports/monthly")
    def monthly():
        return jsonify(reports.monthly_summary(request.args.get("month")))

    return app

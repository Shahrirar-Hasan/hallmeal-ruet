"""The five business modules: students, menu, booking, billing(+payment), reports."""
from datetime import date
from .errors import NotFound, ValidationError
from .meals import MealFactory
from .pricing import CATEGORIES, get_strategy


def _row(r):
    return dict(r) if r else None


def _check_day(day):
    try:
        return date.fromisoformat(day)
    except (TypeError, ValueError):
        raise ValidationError("date must be YYYY-MM-DD")


def _check_month(month):
    if not (isinstance(month, str) and len(month) == 7 and month[4] == "-"
            and month[:4].isdigit() and month[5:].isdigit() and 1 <= int(month[5:]) <= 12):
        raise ValidationError("month must be YYYY-MM")
    return month


class StudentService:  # Module 1
    def __init__(self, db):
        self.db = db

    def add(self, name, roll, category="regular"):
        if not name or not roll:
            raise ValidationError("name and roll are required")
        if category not in CATEGORIES:
            raise ValidationError(f"unknown category: {category}")
        try:
            cur = self.db.execute("INSERT INTO students(name,roll,category) VALUES(?,?,?)",
                                  (name.strip(), roll.strip(), category))
        except Exception:
            raise ValidationError("roll already registered")
        self.db.commit()
        return self.get(cur.lastrowid)

    def get(self, sid):
        row = self.db.execute("SELECT * FROM students WHERE id=?", (sid,)).fetchone()
        if not row:
            raise NotFound("student not found")
        return _row(row)

    def list(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM students ORDER BY id")]


class MenuService:  # Module 2
    def __init__(self, db):
        self.db = db

    def add_item(self, day, meal_type, item, price=None):
        _check_day(day)
        meal = MealFactory.create(meal_type, item, day, price)
        cur = self.db.execute("INSERT INTO menu(day,meal_type,item,price) VALUES(?,?,?,?)",
                              (meal.day, meal.meal_type, meal.item, meal.price))
        self.db.commit()
        return self.get(cur.lastrowid)

    def get(self, mid):
        row = self.db.execute("SELECT * FROM menu WHERE id=?", (mid,)).fetchone()
        if not row:
            raise NotFound("menu item not found")
        return _row(row)

    def list_day(self, day):
        _check_day(day)
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM menu WHERE day=? ORDER BY id", (day,))]


class BookingService:  # Module 3
    def __init__(self, db, clock=date.today):
        self.db, self.clock = db, clock

    def book(self, student_id, menu_id):
        StudentService(self.db).get(student_id)
        item = MenuService(self.db).get(menu_id)
        if date.fromisoformat(item["day"]) < self.clock():
            raise ValidationError("cannot book a meal in the past")
        try:
            cur = self.db.execute("INSERT INTO bookings(student_id,menu_id) VALUES(?,?)",
                                  (student_id, menu_id))
        except Exception:
            raise ValidationError("meal already booked")
        self.db.commit()
        return {"id": cur.lastrowid, "student_id": student_id, "menu_id": menu_id}

    def cancel(self, booking_id):
        row = self.db.execute("SELECT b.id, m.day FROM bookings b JOIN menu m "
                              "ON m.id=b.menu_id WHERE b.id=?", (booking_id,)).fetchone()
        if not row:
            raise NotFound("booking not found")
        if date.fromisoformat(row["day"]) <= self.clock():
            raise ValidationError("only future meals can be cancelled")
        self.db.execute("DELETE FROM bookings WHERE id=?", (booking_id,))
        self.db.commit()


class BillingService:  # Module 4
    def __init__(self, db):
        self.db = db

    def bill(self, student_id, month):
        _check_month(month)
        student = StudentService(self.db).get(student_id)
        prices = [r["price"] for r in self.db.execute(
            "SELECT m.price FROM bookings b JOIN menu m ON m.id=b.menu_id "
            "WHERE b.student_id=? AND substr(m.day,1,7)=?", (student_id, month))]
        total = get_strategy(student["category"]).total(prices)
        paid = self.db.execute("SELECT COALESCE(SUM(amount),0) FROM payments "
                               "WHERE student_id=? AND month=?", (student_id, month)).fetchone()[0]
        return {"student_id": student_id, "month": month, "meals": len(prices),
                "total": total, "paid": round(paid, 2), "due": round(total - paid, 2)}


class PaymentService:  # Module 4b (uses the gateway adapter)
    def __init__(self, db, gateway):
        self.db, self.gateway = db, gateway

    def pay(self, student_id, month, amount, phone):
        if not phone:
            raise ValidationError("phone is required")
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ValidationError("amount must be a number")
        if amount <= 0:
            raise ValidationError("amount must be positive")
        due = BillingService(self.db).bill(student_id, month)["due"]
        if amount > due:
            raise ValidationError("amount is more than the due bill")
        ref = self.gateway.pay(phone, amount)   # may raise PaymentError
        self.db.execute("INSERT INTO payments(student_id,month,amount,ref) VALUES(?,?,?,?)",
                        (student_id, month, amount, ref))
        self.db.commit()
        return {"ref": ref, "amount": amount, "due": round(due - amount, 2)}


class ReportService:  # Module 5
    def __init__(self, db):
        self.db = db

    def daily_counts(self, day):
        """How many plates the cook must prepare for each meal type."""
        _check_day(day)
        rows = self.db.execute(
            "SELECT m.meal_type, COUNT(b.id) c FROM menu m LEFT JOIN bookings b "
            "ON b.menu_id=m.id WHERE m.day=? GROUP BY m.meal_type", (day,))
        return {r["meal_type"]: r["c"] for r in rows}

    def monthly_summary(self, month):
        _check_month(month)
        billing = BillingService(self.db)
        ids = [s["id"] for s in StudentService(self.db).list()]
        billed = sum(billing.bill(i, month)["total"] for i in ids)
        collected = self.db.execute("SELECT COALESCE(SUM(amount),0) FROM payments "
                                    "WHERE month=?", (month,)).fetchone()[0]
        return {"month": month, "billed": round(billed, 2),
                "collected": round(collected, 2), "outstanding": round(billed - collected, 2)}

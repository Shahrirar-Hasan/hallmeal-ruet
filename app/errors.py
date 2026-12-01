class AppError(Exception):
    status = 400


class ValidationError(AppError):
    status = 400


class NotFound(AppError):
    status = 404


class PaymentError(AppError):
    status = 502

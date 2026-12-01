"""Pattern 3 (Structural): Adapter - hides the third-party bKash-style SDK
behind our own PaymentGateway interface."""
from abc import ABC, abstractmethod
from .errors import PaymentError


class PaymentGateway(ABC):
    @abstractmethod
    def pay(self, phone, amount):
        """Charge `amount` from `phone`; return a reference string."""


class FakeBkashSDK:
    """Stands in for a real third-party SDK with a different API shape."""
    def create_payment(self, msisdn, amount_str):
        return {"trxID": "TRX" + msisdn[-4:] + amount_str.replace(".", ""),
                "status": "Completed"}


class BkashAdapter(PaymentGateway):
    def __init__(self, sdk=None):
        self.sdk = sdk or FakeBkashSDK()

    def pay(self, phone, amount):
        try:
            reply = self.sdk.create_payment(msisdn=phone, amount_str=f"{amount:.2f}")
        except Exception as exc:  # network / SDK failure
            raise PaymentError(f"gateway unreachable: {exc}")
        if reply.get("status") != "Completed":
            raise PaymentError("payment was not completed")
        return reply["trxID"]

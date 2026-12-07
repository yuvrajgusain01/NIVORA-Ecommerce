
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal


class PaymentCreate(BaseModel):
    order_id: int
    gateway: str = Field(min_length=2, max_length=50)


class PaymentResponse(BaseModel):
    payment_id: int
    order_id: int
    gateway: str
    gateway_order_id: str
    gateway_payment_id: str | None
    amount: Decimal
    currency: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class PaymentVerify(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str
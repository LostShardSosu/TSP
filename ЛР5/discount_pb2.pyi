from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional

DESCRIPTOR: _descriptor.FileDescriptor

class DiscountRequest(_message.Message):
    __slots__ = ("user_id", "original_price", "coupon_code")
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    ORIGINAL_PRICE_FIELD_NUMBER: _ClassVar[int]
    COUPON_CODE_FIELD_NUMBER: _ClassVar[int]
    user_id: int
    original_price: float
    coupon_code: str
    def __init__(self, user_id: _Optional[int] = ..., original_price: _Optional[float] = ..., coupon_code: _Optional[str] = ...) -> None: ...

class DiscountResponse(_message.Message):
    __slots__ = ("price_before", "sale", "price_after_sale", "is_sale_work", "text_message")
    PRICE_BEFORE_FIELD_NUMBER: _ClassVar[int]
    SALE_FIELD_NUMBER: _ClassVar[int]
    PRICE_AFTER_SALE_FIELD_NUMBER: _ClassVar[int]
    IS_SALE_WORK_FIELD_NUMBER: _ClassVar[int]
    TEXT_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    price_before: float
    sale: float
    price_after_sale: float
    is_sale_work: bool
    text_message: str
    def __init__(self, price_before: _Optional[float] = ..., sale: _Optional[float] = ..., price_after_sale: _Optional[float] = ..., is_sale_work: _Optional[bool] = ..., text_message: _Optional[str] = ...) -> None: ...

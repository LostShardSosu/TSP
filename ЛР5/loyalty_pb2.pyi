from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class LoyaltyTier(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    BRONZE: _ClassVar[LoyaltyTier]
    SILVER: _ClassVar[LoyaltyTier]
    GOLD: _ClassVar[LoyaltyTier]
BRONZE: LoyaltyTier
SILVER: LoyaltyTier
GOLD: LoyaltyTier

class EarnPointsRequest(_message.Message):
    __slots__ = ("user_id", "order_amount")
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    ORDER_AMOUNT_FIELD_NUMBER: _ClassVar[int]
    user_id: int
    order_amount: float
    def __init__(self, user_id: _Optional[int] = ..., order_amount: _Optional[float] = ...) -> None: ...

class EarnPointsResponse(_message.Message):
    __slots__ = ("earned_points", "tier", "text_message")
    EARNED_POINTS_FIELD_NUMBER: _ClassVar[int]
    TIER_FIELD_NUMBER: _ClassVar[int]
    TEXT_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    earned_points: int
    tier: LoyaltyTier
    text_message: str
    def __init__(self, earned_points: _Optional[int] = ..., tier: _Optional[_Union[LoyaltyTier, str]] = ..., text_message: _Optional[str] = ...) -> None: ...

class RedeemPointsRequest(_message.Message):
    __slots__ = ("user_id", "order_amount", "points_to_redeem")
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    ORDER_AMOUNT_FIELD_NUMBER: _ClassVar[int]
    POINTS_TO_REDEEM_FIELD_NUMBER: _ClassVar[int]
    user_id: int
    order_amount: float
    points_to_redeem: int
    def __init__(self, user_id: _Optional[int] = ..., order_amount: _Optional[float] = ..., points_to_redeem: _Optional[int] = ...) -> None: ...

class RedeemPointsResponse(_message.Message):
    __slots__ = ("price_before", "redeemed_points", "remaining_points", "final_price", "is_redeemed", "text_message")
    PRICE_BEFORE_FIELD_NUMBER: _ClassVar[int]
    REDEEMED_POINTS_FIELD_NUMBER: _ClassVar[int]
    REMAINING_POINTS_FIELD_NUMBER: _ClassVar[int]
    FINAL_PRICE_FIELD_NUMBER: _ClassVar[int]
    IS_REDEEMED_FIELD_NUMBER: _ClassVar[int]
    TEXT_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    price_before: float
    redeemed_points: int
    remaining_points: int
    final_price: float
    is_redeemed: bool
    text_message: str
    def __init__(self, price_before: _Optional[float] = ..., redeemed_points: _Optional[int] = ..., remaining_points: _Optional[int] = ..., final_price: _Optional[float] = ..., is_redeemed: _Optional[bool] = ..., text_message: _Optional[str] = ...) -> None: ...

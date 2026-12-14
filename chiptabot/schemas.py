from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

PositiveID = Annotated[int, Field(gt=0, le=2_147_483_647)]


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


class MatchView(ApiModel):

    id: int
    title: str
    stadium: str
    starts_at: datetime


class Offer(ApiModel):
    match_id: int
    sector_id: int
    sector_code: str
    seat_id: int
    row: int
    number: int
    tariff_id: int
    tariff_version: int
    ticket_type: str
    amount_minor: str


class ReserveRequest(ApiModel):
    seat_id: PositiveID
    tariff_id: PositiveID
    tariff_version: PositiveID


class OrderView(ApiModel):
    id: UUID = Field(serialization_alias="orderId")
    status: Literal["HELD", "PAYMENT_PENDING", "PAID", "EXPIRED"]
    match_title: str
    sector: str
    gate: str
    row: int
    number: int
    ticket_type: str
    amount_minor: str
    expires_at: datetime
    server_now: datetime
    allowed_actions: list[str]


class TicketView(ApiModel):
    order: OrderView
    qr_token: str
    used: bool


class SessionRequest(ApiModel):
    init_data: str = Field(min_length=1, max_length=8192)


class ScanRequest(ApiModel):
    scan_id: UUID
    qr_token: str = Field(max_length=132)

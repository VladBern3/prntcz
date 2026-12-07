"""Quotes: authoritative server-side prices (the same service prnter's tools call)."""

import uuid
from dataclasses import asdict

from fastapi import APIRouter, HTTPException, status

from app.api.deps import DB, CurrentPrincipal
from app.schemas.quotes import QuoteOut, QuoteRequest, StockLine, StockRequest
from app.services import pricing

router = APIRouter(tags=["quotes"])


def _invalid(e: pricing.PricingError) -> HTTPException:
    return HTTPException(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        {"code": "invalid_quote", "errors": [asdict(x) for x in e.errors]},
    )


@router.post("/quotes", response_model=QuoteOut, status_code=status.HTTP_201_CREATED)
def create(body: QuoteRequest, db: DB, principal: CurrentPrincipal) -> QuoteOut:
    try:
        out = pricing.create_quote(db, principal, body, source="api")
    except pricing.PricingError as e:
        raise _invalid(e) from None
    db.commit()
    return out


@router.get("/quotes/{quote_id}", response_model=QuoteOut)
def get(quote_id: uuid.UUID, db: DB, principal: CurrentPrincipal) -> QuoteOut:
    return pricing.get_quote(db, principal, quote_id)


@router.post("/stock", response_model=list[StockLine])
def stock(body: StockRequest, db: DB, principal: CurrentPrincipal) -> list[StockLine]:
    try:
        return pricing.check_stock(db, body)
    except pricing.PricingError as e:
        raise _invalid(e) from None

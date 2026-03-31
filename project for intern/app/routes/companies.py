"""
Companies route — GET /companies
Returns list of all available companies.
"""

from fastapi import APIRouter
from app.schemas import CompanyListResponse, CompanySchema
from app.services.stock_service import list_companies

router = APIRouter(tags=["Companies"])


@router.get(
    "/companies",
    response_model=CompanyListResponse,
    summary="List all companies",
    description="Returns a list of all available companies with their symbol, name, and sector.",
)
async def get_companies():
    companies = list_companies()
    return CompanyListResponse(
        count=len(companies),
        companies=[CompanySchema(**c) for c in companies],
    )

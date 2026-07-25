from fastapi import APIRouter

router = APIRouter(tags=["Valuation"])


@router.get("/valuation")
def get_valuation():
    return {"message": "Valuation endpoint is not implemented yet"}

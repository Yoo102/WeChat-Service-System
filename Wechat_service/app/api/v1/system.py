from fastapi import APIRouter, status

router = APIRouter()


@router.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint for monitoring."""
    return {"status": "ok"}

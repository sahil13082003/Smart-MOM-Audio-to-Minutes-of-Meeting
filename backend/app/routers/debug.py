from fastapi import APIRouter
from app.services.debug_helper import check_environment_status

router = APIRouter()

@router.get("/debug/environment")
async def check_environment():
    """
    Debug endpoint to check environment setup and API connectivity.
    """
    try:
        status = check_environment_status()
        return {
            "status": "success",
            "environment": status
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@router.get("/debug/health")
async def health_check():
    """
    Simple health check endpoint.
    """
    return {
        "status": "healthy",
        "message": "MOM Generator API is running"
    }
from typing import Any, Dict, Optional
from fastapi.responses import JSONResponse


def success_response(data: Any = None, message: str = "Success", status_code: int = 200) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": True,
            "message": message,
            "data": data
        }
    )


def error_response(message: str = "Error", status_code: int = 400, details: Optional[Dict] = None) -> JSONResponse:
    content = {
        "success": False,
        "message": message
    }
    if details:
        content["details"] = details
    
    return JSONResponse(
        status_code=status_code,
        content=content
    ) 
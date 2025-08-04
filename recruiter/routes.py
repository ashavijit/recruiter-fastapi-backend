from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from middleware.auth import get_current_user
from recruiter.models import RecruiterCreate, RecruiterUpdate, Recruiter, RecruiterFilter
from recruiter.services import RecruiterService
from utils.response import success_response, error_response

router = APIRouter(prefix="/recruiter", tags=["Recruiters"])
recruiter_service = RecruiterService()


@router.post("/add-recruiter", response_model=Recruiter)
async def add_recruiter(
    recruiter_data: RecruiterCreate,
    current_user: str = Depends(get_current_user)
):
    """Add a new recruiter."""
    try:
        recruiter = await recruiter_service.create_recruiter(recruiter_data, current_user)
        return success_response(data=recruiter.model_dump(), message="Recruiter added successfully")
    except ValueError as e:
        # Handle duplicate recruiter error
        return error_response(message=str(e), status_code=409)
    except Exception as e:
        return error_response(message="Failed to add recruiter", details=str(e))


@router.get("/get-recruiters", response_model=List[Recruiter])
async def get_recruiters(
    follow_up_due: Optional[bool] = Query(None, description="Filter recruiters due for follow-up"),
    max_follow_ups_reached: Optional[bool] = Query(None, description="Filter recruiters who reached max follow-ups"),
    company: Optional[str] = Query(None, description="Filter by company name"),
    current_user: str = Depends(get_current_user)
):
    """Get all recruiters with optional filters."""
    try:
        filters = {}
        if follow_up_due is not None:
            filters["follow_up_due"] = follow_up_due
        if max_follow_ups_reached is not None:
            filters["max_follow_ups_reached"] = max_follow_ups_reached
        if company:
            filters["company"] = company
        
        recruiters = await recruiter_service.get_recruiters(current_user, filters)
        return success_response(data=[r.model_dump() for r in recruiters], message="Recruiters retrieved successfully")
    except Exception as e:
        return error_response(message="Failed to retrieve recruiters", details=str(e))


@router.get("/recruiter/{recruiter_id}", response_model=Recruiter)
async def get_recruiter(
    recruiter_id: str,
    current_user: str = Depends(get_current_user)
):
    """Get a specific recruiter by ID."""
    try:
        recruiter = await recruiter_service.get_recruiter(recruiter_id, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found", status_code=404)
        
        return success_response(data=recruiter.model_dump(), message="Recruiter retrieved successfully")
    except Exception as e:
        return error_response(message="Failed to retrieve recruiter", details=str(e))


@router.put("/update-recruiter/{recruiter_id}", response_model=Recruiter)
async def update_recruiter(
    recruiter_id: str,
    update_data: RecruiterUpdate,
    current_user: str = Depends(get_current_user)
):
    """Update a recruiter."""
    try:
        recruiter = await recruiter_service.update_recruiter(recruiter_id, update_data, current_user)
        if not recruiter:
            return error_response(message="Recruiter not found or update failed", status_code=404)
        
        return success_response(data=recruiter.model_dump(), message="Recruiter updated successfully")
    except Exception as e:
        return error_response(message="Failed to update recruiter", details=str(e))


@router.delete("/delete-recruiter/{recruiter_id}")
async def delete_recruiter(
    recruiter_id: str,
    current_user: str = Depends(get_current_user)
):
    """Delete a recruiter."""
    try:
        success = await recruiter_service.delete_recruiter(recruiter_id, current_user)
        if not success:
            return error_response(message="Recruiter not found or delete failed", status_code=404)
        
        return success_response(message="Recruiter deleted successfully")
    except Exception as e:
        return error_response(message="Failed to delete recruiter", details=str(e)) 
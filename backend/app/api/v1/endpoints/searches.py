from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.models.user import User
from app.models.job import SavedSearch
from app.schemas.search import SavedSearchCreate, SavedSearchUpdate, SavedSearchResponse
from app.services.job_pipeline import process_search_pipeline

router = APIRouter()

@router.get("/", response_model=List[SavedSearchResponse])
def get_saved_searches(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> Any:
    """Get all saved searches for the current user."""
    searches = db.query(SavedSearch).filter(
        SavedSearch.user_id == current_user.id,
        SavedSearch.is_active == True
    ).offset(skip).limit(limit).all()
    return searches

@router.post("/", response_model=SavedSearchResponse)
def create_saved_search(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_in: SavedSearchCreate,
) -> Any:
    """Create a new saved search."""
    search = SavedSearch(
        user_id=current_user.id,
        name=search_in.name,
        keywords=search_in.keywords,
        location=search_in.location,
        salary_min=search_in.salary_min,
        salary_max=search_in.salary_max,
        job_type=search_in.job_type,
        remote_preference=search_in.remote_preference,
        visa_sponsorship_required=search_in.visa_sponsorship_required,
        company_blacklist=search_in.company_blacklist,
        company_whitelist=search_in.company_whitelist,
        sources=search_in.sources,
        schedule=search_in.schedule,
        is_active=True
    )
    db.add(search)
    db.commit()
    db.refresh(search)
    return search

@router.get("/{search_id}", response_model=SavedSearchResponse)
def get_saved_search(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_id: int,
) -> Any:
    """Get a specific saved search."""
    search = db.query(SavedSearch).filter(
        SavedSearch.id == search_id,
        SavedSearch.user_id == current_user.id
    ).first()
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved search not found"
        )
    return search

@router.put("/{search_id}", response_model=SavedSearchResponse)
def update_saved_search(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_id: int,
    search_in: SavedSearchUpdate,
) -> Any:
    """Update a saved search."""
    search = db.query(SavedSearch).filter(
        SavedSearch.id == search_id,
        SavedSearch.user_id == current_user.id
    ).first()
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved search not found"
        )
    
    # Update fields
    update_data = search_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(search, field, value)
    
    db.commit()
    db.refresh(search)
    return search

@router.delete("/{search_id}")
def delete_saved_search(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_id: int,
) -> Any:
    """Delete a saved search (soft delete)."""
    search = db.query(SavedSearch).filter(
        SavedSearch.id == search_id,
        SavedSearch.user_id == current_user.id
    ).first()
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved search not found"
        )
    
    search.is_active = False  # Soft delete
    db.commit()
    return {"message": "Saved search deleted successfully"}

@router.post("/{search_id}/run")
async def run_search(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_id: int,
    background_tasks: BackgroundTasks,
) -> Any:
    """Run a saved search to fetch new jobs."""
    search = db.query(SavedSearch).filter(
        SavedSearch.id == search_id,
        SavedSearch.user_id == current_user.id,
        SavedSearch.is_active == True
    ).first()
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved search not found"
        )
    
    # Run synchronously to provide immediate result for E2E flow
    result = await process_search_pipeline(db, search)
    return {"message": "Search completed", **result}

@router.post("/{search_id}/toggle")
def toggle_search(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_id: int,
) -> Any:
    """Toggle a saved search on/off."""
    search = db.query(SavedSearch).filter(
        SavedSearch.id == search_id,
        SavedSearch.user_id == current_user.id
    ).first()
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved search not found"
        )
    
    search.is_active = not search.is_active
    db.commit()
    
    return {
        "message": f"Search {'activated' if search.is_active else 'deactivated'} successfully",
        "search_id": search_id,
        "is_active": search.is_active
    }

@router.get("/{search_id}/stats")
def get_search_stats(
    *,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    search_id: int,
) -> Any:
    """Get statistics for a saved search."""
    search = db.query(SavedSearch).filter(
        SavedSearch.id == search_id,
        SavedSearch.user_id == current_user.id
    ).first()
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved search not found"
        )
    
    # Get jobs for this search (simplified - in real implementation you'd track this)
    from app.models.job import JobClean
    from datetime import datetime, timedelta
    
    # Get jobs created after the search was last updated
    recent_jobs = db.query(JobClean).filter(
        JobClean.created_at >= search.updated_at
    ).count()
    
    # Get jobs by source for this search
    from sqlalchemy import func
    jobs_by_source = db.query(JobClean).with_entities(
        JobClean.source,
        func.count(JobClean.id).label('count')
    ).filter(
        JobClean.created_at >= search.updated_at
    ).group_by(JobClean.source).all()
    
    return {
        "search_id": search_id,
        "search_name": search.name,
        "is_active": search.is_active,
        "recent_jobs": recent_jobs,
        "jobs_by_source": [
            {"source": source, "count": count} 
            for source, count in jobs_by_source
        ],
        "last_run": search.updated_at
    }

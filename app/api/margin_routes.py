from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from datetime import date
from app.models.margin_account_summary_schema import MarginAccountSummaryCreate, MarginAccountSummaryUpdate, MarginAccountSummaryResponse
from app.services.margin_service import MarginAccountSummaryService
from app.core.logger import get_logger

router = APIRouter()
service = MarginAccountSummaryService()
logger = get_logger("api.margin_accounts")


@router.get("/", response_model=List[MarginAccountSummaryResponse])
async def get_margin_account_summaries(
    business_date: Optional[str] = Query(None, description="Filter by business date (YYYYMMDD format, e.g., 20241123)")
):
    """Get all margin account summaries, optionally filtered by business date"""
    if business_date:
        logger.info(f"API: GET /margin-accounts - Fetching summaries for date: {business_date}")
    else:
        logger.info("API: GET /margin-accounts - Fetching all summaries")
    
    try:
        if business_date:
            # Validate YYYYMMDD format
            if len(business_date) != 8 or not business_date.isdigit():
                raise HTTPException(status_code=400, detail="Invalid date format. Use YYYYMMDD (e.g., 20241123)")
            
            # Convert YYYYMMDD string to date object
            try:
                parsed_date = date(int(business_date[:4]), int(business_date[4:6]), int(business_date[6:8]))
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid date. Use valid YYYYMMDD format (e.g., 20241123)")
            
            summaries = service.get_summaries_by_business_date(parsed_date)
        else:
            summaries = service.get_all_summaries()
        
        logger.info(f"API: GET /margin-accounts - Successfully returned {len(summaries)} summaries")
        return summaries
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: GET /margin-accounts - Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{summary_id}", response_model=MarginAccountSummaryResponse)
async def get_margin_account_summary(summary_id: int):
    """Get margin account summary by ID"""
    logger.info(f"API: GET /margin-accounts/{summary_id} - Fetching summary")
    
    try:
        summary = service.get_summary_by_id(summary_id)
        if not summary:
            logger.warning(f"API: GET /margin-accounts/{summary_id} - Summary not found")
            raise HTTPException(status_code=404, detail="Margin account summary not found")
        
        logger.info(f"API: GET /margin-accounts/{summary_id} - Summary found: {summary.header_account_id}")
        return summary
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: GET /margin-accounts/{summary_id} - Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/", response_model=MarginAccountSummaryResponse, status_code=status.HTTP_201_CREATED)
async def create_margin_account_summary(summary_data: MarginAccountSummaryCreate):
    """Create new margin account summary"""
    logger.info(f"API: POST /margin-accounts - Creating summary for account: {summary_data.header_account_id}")
    
    try:
        new_summary = service.create_summary(summary_data)
        logger.info(f"API: POST /margin-accounts - Summary created successfully with ID: {new_summary.id}")
        return new_summary
    except ValueError as e:
        logger.warning(f"API: POST /margin-accounts - Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"API: POST /margin-accounts - Error creating summary: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/bulk", response_model=List[MarginAccountSummaryResponse], status_code=status.HTTP_201_CREATED)
async def bulk_create_margin_account_summaries(summaries_data: List[MarginAccountSummaryCreate]):
    """Bulk create margin account summaries using transaction"""
    logger.info(f"API: POST /margin-accounts/bulk - Creating {len(summaries_data)} summaries")
    
    try:
        if not summaries_data:
            raise HTTPException(status_code=400, detail="No summaries data provided")
        
        if len(summaries_data) > 100:  # Reasonable limit
            raise HTTPException(status_code=400, detail="Too many summaries. Maximum 100 allowed per bulk operation")
        
        created_summaries = service.bulk_create_summaries(summaries_data)
        logger.info(f"API: POST /margin-accounts/bulk - Successfully created {len(created_summaries)} summaries")
        return created_summaries
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"API: POST /margin-accounts/bulk - Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"API: POST /margin-accounts/bulk - Error in bulk creation: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{summary_id}", response_model=MarginAccountSummaryResponse)
async def update_margin_account_summary(summary_id: int, summary_data: MarginAccountSummaryUpdate):
    """Update margin account summary"""
    logger.info(f"API: PUT /margin-accounts/{summary_id} - Updating summary")
    
    try:
        updated_summary = service.update_summary(summary_id, summary_data)
        if not updated_summary:
            logger.warning(f"API: PUT /margin-accounts/{summary_id} - Summary not found")
            raise HTTPException(status_code=404, detail="Margin account summary not found")
        
        logger.info(f"API: PUT /margin-accounts/{summary_id} - Summary updated successfully")
        return updated_summary
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"API: PUT /margin-accounts/{summary_id} - Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"API: PUT /margin-accounts/{summary_id} - Error updating summary: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{summary_id}")
async def delete_margin_account_summary(summary_id: int):
    """Delete margin account summary"""
    logger.info(f"API: DELETE /margin-accounts/{summary_id} - Deleting summary")
    
    try:
        success = service.delete_summary(summary_id)
        if not success:
            logger.warning(f"API: DELETE /margin-accounts/{summary_id} - Summary not found")
            raise HTTPException(status_code=404, detail="Margin account summary not found")
        
        logger.info(f"API: DELETE /margin-accounts/{summary_id} - Summary deleted successfully")
        return {"message": "Margin account summary deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API: DELETE /margin-accounts/{summary_id} - Error deleting summary: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
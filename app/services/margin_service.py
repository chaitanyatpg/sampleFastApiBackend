from typing import List, Optional
from datetime import date
from app.models.margin_account_summary_schema import MarginAccountSummaryCreate, MarginAccountSummaryUpdate, MarginAccountSummaryResponse
from app.repositories.margin_repository import MarginAccountSummaryRepository
from app.core.logger import get_logger

logger = get_logger("margin_service")


class MarginAccountSummaryService:
    def __init__(self):
        self.repository = MarginAccountSummaryRepository()
        logger.info("Initialized MarginAccountSummaryService")

    def get_all_summaries(self) -> List[MarginAccountSummaryResponse]:
        """Get all margin account summaries"""
        logger.info("Service: Fetching all margin account summaries")
        
        try:
            summaries = self.repository.get_all()
            logger.info(f"Service: Found {len(summaries)} margin account summaries")
            return summaries
        except Exception as e:
            logger.error(f"Service: Error fetching all summaries: {str(e)}")
            raise

    def get_summary_by_id(self, summary_id: int) -> Optional[MarginAccountSummaryResponse]:
        """Get margin account summary by ID"""
        logger.info(f"Service: Fetching margin account summary with ID: {summary_id}")
        
        try:
            summary = self.repository.get_by_id(summary_id)
            if summary:
                logger.info(f"Service: Found summary for account: {summary.header_account_id}")
            else:
                logger.warning(f"Service: No summary found with ID: {summary_id}")
            return summary
        except Exception as e:
            logger.error(f"Service: Error fetching summary ID {summary_id}: {str(e)}")
            raise

    def create_summary(self, summary_data: MarginAccountSummaryCreate) -> MarginAccountSummaryResponse:
        """Create new margin account summary"""
        logger.info(f"Service: Creating margin account summary for account: {summary_data.header_account_id}")
        
        try:
            # Business validation
            self._validate_create_data(summary_data)
            
            new_summary = self.repository.create(summary_data)
            logger.info(f"Service: Summary created successfully with ID: {new_summary.id}")
            return new_summary
        except Exception as e:
            logger.error(f"Service: Error creating summary: {str(e)}")
            raise

    def update_summary(self, summary_id: int, summary_data: MarginAccountSummaryUpdate) -> Optional[MarginAccountSummaryResponse]:
        """Update margin account summary"""
        logger.info(f"Service: Updating margin account summary with ID: {summary_id}")
        
        try:
            # Check if summary exists
            existing_summary = self.repository.get_by_id(summary_id)
            if not existing_summary:
                logger.warning(f"Service: Summary with ID {summary_id} not found for update")
                return None
            
            # Business validation
            self._validate_update_data(summary_data)
            
            updated_summary = self.repository.update(summary_id, summary_data)
            if updated_summary:
                logger.info(f"Service: Summary with ID {summary_id} updated successfully")
            return updated_summary
        except Exception as e:
            logger.error(f"Service: Error updating summary ID {summary_id}: {str(e)}")
            raise

    def delete_summary(self, summary_id: int) -> bool:
        """Delete margin account summary"""
        logger.info(f"Service: Deleting margin account summary with ID: {summary_id}")
        
        try:
            # Check if summary exists
            existing_summary = self.repository.get_by_id(summary_id)
            if not existing_summary:
                logger.warning(f"Service: Summary with ID {summary_id} not found for deletion")
                return False
            
            success = self.repository.delete(summary_id)
            if success:
                logger.info(f"Service: Summary with ID {summary_id} deleted successfully")
            else:
                logger.error(f"Service: Failed to delete summary with ID {summary_id}")
            return success
        except Exception as e:
            logger.error(f"Service: Error deleting summary ID {summary_id}: {str(e)}")
            raise

    def get_summaries_by_business_date(self, business_date: date) -> List[MarginAccountSummaryResponse]:
        """Get all margin account summaries for a specific business date"""
        logger.info(f"Service: Fetching summaries for business date: {business_date}")
        
        try:
            summaries = self.repository.get_by_business_date(business_date)
            logger.info(f"Service: Found {len(summaries)} summaries for date: {business_date}")
            return summaries
        except Exception as e:
            logger.error(f"Service: Error fetching summaries for date {business_date}: {str(e)}")
            raise

    def bulk_create_summaries(self, summaries_data: List[MarginAccountSummaryCreate]) -> List[MarginAccountSummaryResponse]:
        """Bulk create margin account summaries using transaction"""
        logger.info(f"Service: Bulk creating {len(summaries_data)} margin account summaries")
        
        try:
            # Validate all data first
            for i, summary_data in enumerate(summaries_data):
                self._validate_create_data(summary_data, f"Item {i+1}")
            
            created_summaries = self.repository.bulk_create_transaction_example(summaries_data)
            logger.info(f"Service: Bulk creation completed successfully. Created {len(created_summaries)} summaries")
            return created_summaries
        except Exception as e:
            logger.error(f"Service: Error in bulk create: {str(e)}")
            raise

    def _validate_create_data(self, summary_data: MarginAccountSummaryCreate, context: str = ""):
        """Validate data for creation"""
        prefix = f"{context}: " if context else ""
        
        if not summary_data.header_account_id or not summary_data.header_account_id.strip():
            raise ValueError(f"{prefix}Header account ID cannot be empty")
        
        if not summary_data.margin_center or not summary_data.margin_center.strip():
            raise ValueError(f"{prefix}Margin center cannot be empty")
        
        if not summary_data.business_date:
            raise ValueError(f"{prefix}Business date is required")
        
        # Business date should not be in the future
        if summary_data.business_date > date.today():
            raise ValueError(f"{prefix}Business date cannot be in the future")

    def _validate_update_data(self, summary_data: MarginAccountSummaryUpdate):
        """Validate data for update"""
        if summary_data.header_account_id is not None and not summary_data.header_account_id.strip():
            raise ValueError("Header account ID cannot be empty")
        
        if summary_data.margin_center is not None and not summary_data.margin_center.strip():
            raise ValueError("Margin center cannot be empty")
        
        if summary_data.business_date is not None:
            if summary_data.business_date > date.today():
                raise ValueError("Business date cannot be in the future")
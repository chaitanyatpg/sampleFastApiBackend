from typing import List, Optional
from datetime import date
from app.models.margin_account_summary_schema import MarginAccountSummaryCreate, MarginAccountSummaryUpdate, MarginAccountSummaryResponse
from app.database.oracle import TransactionManager
from app.core.logger import get_logger

logger = get_logger("margin_repository")


class MarginAccountSummaryRepository:
    def __init__(self):
        self.table_name = "MARGINREPORT.MARGIN_ACCOUNT_SUMMARY"
        logger.info("Initialized MarginAccountSummaryRepository")

    def get_all(self) -> List[MarginAccountSummaryResponse]:
        """Get all margin account summaries"""
        logger.info("Repository: Fetching all margin account summaries")
        
        with TransactionManager() as tx:
            query = f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                ORDER BY business_date DESC, header_account_id
            """
            
            rows = tx.execute(query)
            
            summaries = []
            for row in rows:
                # Convert date to YYYYMMDD string format
                date_str = row[3].strftime("%Y%m%d") if row[3] else ""
                summaries.append(MarginAccountSummaryResponse(
                    id=row[0],
                    header_account_id=row[1],
                    margin_center=row[2],
                    business_date=date_str
                ))
            
            logger.info(f"Repository: Retrieved {len(summaries)} margin account summaries")
            return summaries

    def get_by_id(self, summary_id: int) -> Optional[MarginAccountSummaryResponse]:
        """Get margin account summary by ID"""
        logger.debug(f"Repository: Searching for margin account summary with ID: {summary_id}")
        
        with TransactionManager() as tx:
            query = f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                WHERE id = :summary_id
            """
            
            row = tx.execute_one(query, {"summary_id": summary_id})
            
            if row:
                logger.debug(f"Repository: Margin account summary found with ID: {summary_id}")
                # Convert date to YYYYMMDD string format
                date_str = row[3].strftime("%Y%m%d") if row[3] else ""
                return MarginAccountSummaryResponse(
                    id=row[0],
                    header_account_id=row[1],
                    margin_center=row[2],
                    business_date=date_str
                )
            
            logger.debug(f"Repository: No margin account summary found with ID: {summary_id}")
            return None

    def create(self, summary_data: MarginAccountSummaryCreate) -> MarginAccountSummaryResponse:
        """Create new margin account summary"""
        logger.info(f"Repository: Creating margin account summary for account: {summary_data.header_account_id}")
        
        with TransactionManager() as session:
            # Convert YYYYMMDD string to date object
            date_obj = date(
                int(summary_data.business_date[:4]),
                int(summary_data.business_date[4:6]),
                int(summary_data.business_date[6:8])
            )
            
            # Insert new record
            insert_query = f"""
                INSERT INTO {self.table_name} (header_account_id, margin_center, business_date)
                VALUES (:header_account_id, :margin_center, :business_date)
            """
            
            tx.cursor.execute(insert_query, {
                "header_account_id": summary_data.header_account_id,
                "margin_center": summary_data.margin_center,
                "business_date": date_obj
            })
            
            # Get the new ID
            select_query = f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                WHERE header_account_id = :header_account_id 
                AND margin_center = :margin_center 
                AND business_date = :business_date
                AND ROWNUM = 1
                ORDER BY id DESC
            """
            
            row = tx.execute_one(select_query, {
                "header_account_id": summary_data.header_account_id,
                "margin_center": summary_data.margin_center,
                "business_date": date_obj
            })
            # Convert date back to YYYYMMDD string format
            date_str = row[3].strftime("%Y%m%d") if row[3] else ""
            new_summary = MarginAccountSummaryResponse(
                id=row[0],
                header_account_id=row[1],
                margin_center=row[2],
                business_date=date_str
            )
            
            logger.info(f"Repository: Margin account summary created successfully with ID: {new_summary.id}")
            return new_summary

    def update(self, summary_id: int, summary_data: MarginAccountSummaryUpdate) -> Optional[MarginAccountSummaryResponse]:
        """Update margin account summary"""
        logger.info(f"Repository: Updating margin account summary with ID: {summary_id}")
        
        # Build dynamic update query based on provided fields
        update_fields = []
        params = {"summary_id": summary_id}
        
        if summary_data.header_account_id is not None:
            update_fields.append("header_account_id = :header_account_id")
            params["header_account_id"] = summary_data.header_account_id
            
        if summary_data.margin_center is not None:
            update_fields.append("margin_center = :margin_center")
            params["margin_center"] = summary_data.margin_center
            
        if summary_data.business_date is not None:
            # Convert YYYYMMDD string to date object
            date_obj = date(
                int(summary_data.business_date[:4]),
                int(summary_data.business_date[4:6]),
                int(summary_data.business_date[6:8])
            )
            update_fields.append("business_date = :business_date")
            params["business_date"] = date_obj
        
        if not update_fields:
            logger.warning(f"Repository: No fields to update for ID: {summary_id}")
            return self.get_by_id(summary_id)
        
        with TransactionManager() as tx:
            # Update the record
            update_query = f"""
                UPDATE {self.table_name} 
                SET {', '.join(update_fields)}
                WHERE id = :summary_id
            """
            
            tx.cursor.execute(update_query, params)
            
            if tx.cursor.rowcount == 0:
                logger.warning(f"Repository: No rows updated for ID: {summary_id}")
                return None
            
            logger.info(f"Repository: Margin account summary updated successfully for ID: {summary_id}")
            return self.get_by_id(summary_id)

    def delete(self, summary_id: int) -> bool:
        """Delete margin account summary"""
        logger.info(f"Repository: Attempting to delete margin account summary with ID: {summary_id}")
        
        with TransactionManager() as tx:
            delete_query = f"""
                DELETE FROM {self.table_name} 
                WHERE id = :summary_id
            """
            
            tx.cursor.execute(delete_query, {"summary_id": summary_id})
            
            if tx.cursor.rowcount > 0:
                logger.info(f"Repository: Margin account summary deleted successfully for ID: {summary_id}")
                return True
            else:
                logger.warning(f"Repository: No margin account summary found to delete for ID: {summary_id}")
                return False

    def get_by_business_date(self, business_date: date) -> List[MarginAccountSummaryResponse]:
        """Get all margin account summaries for a specific business date"""
        logger.info(f"Repository: Fetching margin account summaries for date: {business_date}")
        
        with TransactionManager() as tx:
            query = f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                WHERE business_date = :business_date
                ORDER BY header_account_id
            """
            
            rows = tx.execute(query, {"business_date": business_date})
            
            summaries = []
            for row in rows:
                # Convert date to YYYYMMDD string format
                date_str = row[3].strftime("%Y%m%d") if row[3] else ""
                summaries.append(MarginAccountSummaryResponse(
                    id=row[0],
                    header_account_id=row[1],
                    margin_center=row[2],
                    business_date=date_str
                ))
            
            logger.info(f"Repository: Retrieved {len(summaries)} summaries for date: {business_date}")
            return summaries

    def bulk_create(self, summaries_data: List[MarginAccountSummaryCreate]) -> List[MarginAccountSummaryResponse]:
        """
        Bulk create margin account summaries within a transaction
        """
        logger.info(f"Repository: Starting bulk create for {len(summaries_data)} summaries")
        
        created_summaries = []
        
        with TransactionManager() as tx:
            for i, summary_data in enumerate(summaries_data):
                logger.debug(f"Repository: Processing summary {i+1}/{len(summaries_data)}")
                
                # Convert YYYYMMDD string to date object
                date_obj = date(
                    int(summary_data.business_date[:4]),
                    int(summary_data.business_date[4:6]),
                    int(summary_data.business_date[6:8])
                )
                
                # Insert record
                insert_query = f"""
                    INSERT INTO {self.table_name} (header_account_id, margin_center, business_date)
                    VALUES (:header_account_id, :margin_center, :business_date)
                """
                
                tx.cursor.execute(insert_query, {
                    "header_account_id": summary_data.header_account_id,
                    "margin_center": summary_data.margin_center,
                    "business_date": date_obj
                })
                
                # Get the created record
                select_query = f"""
                    SELECT id, header_account_id, margin_center, business_date 
                    FROM {self.table_name} 
                    WHERE header_account_id = :header_account_id 
                    AND margin_center = :margin_center 
                    AND business_date = :business_date
                    AND ROWNUM = 1
                    ORDER BY id DESC
                """
                
                row = tx.execute_one(select_query, {
                    "header_account_id": summary_data.header_account_id,
                    "margin_center": summary_data.margin_center,
                    "business_date": date_obj
                })
                
                if row:
                    # Convert date back to YYYYMMDD string format
                    date_str = row[3].strftime("%Y%m%d") if row[3] else ""
                    created_summaries.append(MarginAccountSummaryResponse(
                        id=row[0],
                        header_account_id=row[1],
                        margin_center=row[2],
                        business_date=date_str
                    ))
            
            logger.info(f"Repository: Bulk create completed successfully. Created {len(created_summaries)} summaries")
            return created_summaries
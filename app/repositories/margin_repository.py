from typing import List, Optional, Dict, Any
from datetime import date
from sqlalchemy import text
from app.models.margin_account_summary_schema import MarginAccountSummaryCreate, MarginAccountSummaryUpdate, MarginAccountSummaryResponse
from app.database.oracle import TransactionManager, get_manual_session
from app.core.logger import get_logger

logger = get_logger("margin_repository")


class MarginAccountSummaryRepository:
    def __init__(self):
        self.table_name = "MARGINREPORT.MARGIN_ACCOUNT_SUMMARY"
        logger.info("Initialized MarginAccountSummaryRepository")

    def get_all(self) -> List[MarginAccountSummaryResponse]:
        """Get all margin account summaries"""
        logger.info("Repository: Fetching all margin account summaries")
        
        with TransactionManager() as session:
            query = text(f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                ORDER BY business_date DESC, header_account_id
            """)
            
            result = session.execute(query)
            rows = result.fetchall()
            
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
        
        with TransactionManager() as session:
            query = text(f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                WHERE id = :summary_id
            """)
            
            result = session.execute(query, {"summary_id": summary_id})
            row = result.fetchone()
            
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
            insert_query = text(f"""
                INSERT INTO {self.table_name} (header_account_id, margin_center, business_date)
                VALUES (:header_account_id, :margin_center, :business_date)
                RETURNING id INTO :new_id
            """)
            
            # Oracle RETURNING clause needs a bind variable
            result = session.execute(insert_query, {
                "header_account_id": summary_data.header_account_id,
                "margin_center": summary_data.margin_center,
                "business_date": date_obj,
                "new_id": None  # Oracle will populate this
            })
            
            # Get the new ID (alternative approach for Oracle)
            select_query = text(f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                WHERE header_account_id = :header_account_id 
                AND margin_center = :margin_center 
                AND business_date = :business_date
                AND ROWNUM = 1
                ORDER BY id DESC
            """)
            
            result = session.execute(select_query, {
                "header_account_id": summary_data.header_account_id,
                "margin_center": summary_data.margin_center,
                "business_date": date_obj
            })
            
            row = result.fetchone()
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
        
        with TransactionManager() as session:
            # Update the record
            update_query = text(f"""
                UPDATE {self.table_name} 
                SET {', '.join(update_fields)}
                WHERE id = :summary_id
            """)
            
            result = session.execute(update_query, params)
            
            if result.rowcount == 0:
                logger.warning(f"Repository: No rows updated for ID: {summary_id}")
                return None
            
            logger.info(f"Repository: Margin account summary updated successfully for ID: {summary_id}")
            return self.get_by_id(summary_id)

    def delete(self, summary_id: int) -> bool:
        """Delete margin account summary"""
        logger.info(f"Repository: Attempting to delete margin account summary with ID: {summary_id}")
        
        with TransactionManager() as session:
            delete_query = text(f"""
                DELETE FROM {self.table_name} 
                WHERE id = :summary_id
            """)
            
            result = session.execute(delete_query, {"summary_id": summary_id})
            
            if result.rowcount > 0:
                logger.info(f"Repository: Margin account summary deleted successfully for ID: {summary_id}")
                return True
            else:
                logger.warning(f"Repository: No margin account summary found to delete for ID: {summary_id}")
                return False

    def get_by_business_date(self, business_date: date) -> List[MarginAccountSummaryResponse]:
        """Get all margin account summaries for a specific business date"""
        logger.info(f"Repository: Fetching margin account summaries for date: {business_date}")
        
        with TransactionManager() as session:
            query = text(f"""
                SELECT id, header_account_id, margin_center, business_date 
                FROM {self.table_name} 
                WHERE business_date = :business_date
                ORDER BY header_account_id
            """)
            
            result = session.execute(query, {"business_date": business_date})
            rows = result.fetchall()
            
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

    def bulk_create_transaction_example(self, summaries_data: List[MarginAccountSummaryCreate]) -> List[MarginAccountSummaryResponse]:
        """
        Example of multi-query transaction: bulk create with manual session management
        """
        logger.info(f"Repository: Starting bulk create transaction for {len(summaries_data)} summaries")
        
        # Manual session management for complex transaction
        session = get_manual_session()
        created_summaries = []
        
        try:
            # Begin transaction
            for i, summary_data in enumerate(summaries_data):
                logger.debug(f"Repository: Processing summary {i+1}/{len(summaries_data)}")
                
                # Convert YYYYMMDD string to date object
                date_obj = date(
                    int(summary_data.business_date[:4]),
                    int(summary_data.business_date[4:6]),
                    int(summary_data.business_date[6:8])
                )
                
                # Insert record
                insert_query = text(f"""
                    INSERT INTO {self.table_name} (header_account_id, margin_center, business_date)
                    VALUES (:header_account_id, :margin_center, :business_date)
                """)
                
                session.execute(insert_query, {
                    "header_account_id": summary_data.header_account_id,
                    "margin_center": summary_data.margin_center,
                    "business_date": date_obj
                })
                
                # Get the created record
                select_query = text(f"""
                    SELECT id, header_account_id, margin_center, business_date 
                    FROM {self.table_name} 
                    WHERE header_account_id = :header_account_id 
                    AND margin_center = :margin_center 
                    AND business_date = :business_date
                    AND ROWNUM = 1
                    ORDER BY id DESC
                """)
                
                result = session.execute(select_query, {
                    "header_account_id": summary_data.header_account_id,
                    "margin_center": summary_data.margin_center,
                    "business_date": date_obj
                })
                
                row = result.fetchone()
                if row:
                    # Convert date back to YYYYMMDD string format
                    date_str = row[3].strftime("%Y%m%d") if row[3] else ""
                    created_summaries.append(MarginAccountSummaryResponse(
                        id=row[0],
                        header_account_id=row[1],
                        margin_center=row[2],
                        business_date=date_str
                    ))
            
            # Commit all changes
            session.commit()
            logger.info(f"Repository: Bulk create transaction committed successfully. Created {len(created_summaries)} summaries")
            return created_summaries
            
        except Exception as e:
            session.rollback()
            logger.error(f"Repository: Bulk create transaction failed, rolled back: {str(e)}")
            raise
        finally:
            session.close()
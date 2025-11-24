import cx_Oracle
import logging
from contextlib import contextmanager
from app.core.config import settings

logger = logging.getLogger(__name__)

class OracleDatabase:
    def __init__(self):
        self.connection_pool = None
        
    def initialize(self):
        try:
            # Configure Oracle client
            cx_Oracle.init_oracle_client()
            
            # Create connection pool
            self.connection_pool = cx_Oracle.create_pool(
                user=settings.ORACLE_USER,
                password=settings.ORACLE_PASSWORD,
                dsn=f"{settings.ORACLE_HOST}:{settings.ORACLE_PORT}/{settings.ORACLE_SERVICE_NAME}",
                min=5,
                max=20,
                increment=1,
                encoding="UTF-8"
            )
            
            logger.info("Oracle database connection pool initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Oracle database: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Get a connection from the pool - automatically managed"""
        if not self.connection_pool:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        
        connection = self.connection_pool.acquire()
        try:
            yield connection
        finally:
            self.connection_pool.release(connection)
    
    def execute_query(self, query: str, params: dict = None):
        """Execute a raw SQL query"""
        with self.get_connection() as connection:
            try:
                cursor = connection.cursor()
                cursor.execute(query, params or {})
                result = cursor.fetchall()
                connection.commit()
                cursor.close()
                return result
            except Exception as e:
                connection.rollback()
                logger.error(f"Query execution failed: {e}")
                raise
    
    def execute_procedure(self, procedure_name: str, params: dict = None):
        """Execute a stored procedure"""
        with self.get_connection() as connection:
            try:
                cursor = connection.cursor()
                # Format procedure call
                param_list = ', '.join([f":{key}" for key in (params or {}).keys()])
                call_stmt = f"BEGIN {procedure_name}({param_list}); END;"
                
                cursor.execute(call_stmt, params or {})
                connection.commit()
                cursor.close()
                return True
            except Exception as e:
                connection.rollback()
                logger.error(f"Procedure execution failed: {e}")
                raise
    
    def bulk_insert(self, table_name: str, data: list):
        """Perform bulk insert operation"""
        if not data:
            return
            
        with self.get_connection() as connection:
            try:
                cursor = connection.cursor()
                # This is a simplified example - customize based on your needs
                columns = ', '.join(data[0].keys())
                placeholders = ', '.join([f":{key}" for key in data[0].keys()])
                query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
                
                cursor.executemany(query, data)
                connection.commit()
                cursor.close()
                logger.info(f"Bulk inserted {len(data)} records into {table_name}")
            except Exception as e:
                connection.rollback()
                logger.error(f"Bulk insert failed: {e}")
                raise
    
    def health_check(self):
        """Check database connection health"""
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                cursor.execute("SELECT 1 FROM DUAL")
                result = cursor.fetchone()
                cursor.close()
                return result and result[0] == 1
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

# Global database instance
oracle_db = OracleDatabase()

def get_oracle_connection():
    """Dependency to get Oracle database connection"""
    return oracle_db.get_connection()

def init_oracle_db():
    """Initialize Oracle database on startup"""
    oracle_db.initialize()


class TransactionManager:
    """Context manager for handling Oracle transactions manually"""
    
    def __init__(self):
        self.connection = None
        self.cursor = None
        
    def __enter__(self):
        self.connection = oracle_db.connection_pool.acquire()
        self.cursor = self.connection.cursor()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            if exc_type is not None:
                self.connection.rollback()
                logger.error(f"Transaction rolled back due to exception: {exc_val}")
            else:
                self.connection.commit()
                logger.info("Transaction committed successfully")
            oracle_db.connection_pool.release(self.connection)
    
    def execute(self, query: str, params: dict = None):
        """Execute a query within the transaction"""
        self.cursor.execute(query, params or {})
        return self.cursor.fetchall()
    
    def execute_one(self, query: str, params: dict = None):
        """Execute a query and fetch one result within the transaction"""
        self.cursor.execute(query, params or {})
        return self.cursor.fetchone()
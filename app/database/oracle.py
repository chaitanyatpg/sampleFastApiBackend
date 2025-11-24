from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from app.core.config import settings
import cx_Oracle
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()

class OracleDatabase:
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        
    def initialize(self):
        try:
            # Configure Oracle client
            cx_Oracle.init_oracle_client()
            
            # Create engine with connection pooling
            self.engine = create_engine(
                settings.oracle_dsn,
                poolclass=QueuePool,
                pool_size=20,
                max_overflow=30,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=settings.DEBUG
            )
            
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            
            logger.info("Oracle database connection initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Oracle database: {e}")
            raise
    
    def get_session(self):
        """Get a new database session - caller is responsible for closing it"""
        if not self.SessionLocal:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self.SessionLocal()
    
    def get_connection(self):
        """Get raw database connection - caller is responsible for closing it"""
        if not self.engine:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self.engine.connect()
    
    def execute_query(self, query: str, params: dict = None):
        """Execute a raw SQL query"""
        with self.get_session() as session:
            try:
                result = session.execute(text(query), params or {})
                session.commit()
                return result
            except Exception as e:
                session.rollback()
                logger.error(f"Query execution failed: {e}")
                raise
    
    def execute_procedure(self, procedure_name: str, params: dict = None):
        """Execute a stored procedure"""
        with self.get_session() as session:
            try:
                # Format procedure call
                param_list = ', '.join([f":{key}" for key in (params or {}).keys()])
                call_stmt = f"BEGIN {procedure_name}({param_list}); END;"
                
                result = session.execute(text(call_stmt), params or {})
                session.commit()
                return result
            except Exception as e:
                session.rollback()
                logger.error(f"Procedure execution failed: {e}")
                raise
    
    def bulk_insert(self, table_name: str, data: list):
        """Perform bulk insert operation"""
        if not data:
            return
            
        with self.get_session() as session:
            try:
                # This is a simplified example - customize based on your needs
                columns = ', '.join(data[0].keys())
                placeholders = ', '.join([f":{key}" for key in data[0].keys()])
                query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
                
                session.execute(text(query), data)
                session.commit()
                logger.info(f"Bulk inserted {len(data)} records into {table_name}")
            except Exception as e:
                session.rollback()
                logger.error(f"Bulk insert failed: {e}")
                raise
    
    def health_check(self):
        """Check database connection health"""
        try:
            with self.get_session() as session:
                result = session.execute(text("SELECT 1 FROM DUAL"))
                return result.scalar() == 1
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

# Global database instance
oracle_db = OracleDatabase()

def get_oracle_session():
    """Dependency to get Oracle database session"""
    return oracle_db.get_session()

def get_manual_session():
    """Get a manual session for multi-query transactions"""
    return oracle_db.get_session()

def init_oracle_db():
    """Initialize Oracle database on startup"""
    oracle_db.initialize()


class TransactionManager:
    """Context manager for handling Oracle transactions manually"""
    
    def __init__(self):
        self.session = None
        
    def __enter__(self):
        self.session = oracle_db.get_session()
        return self.session
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            if exc_type is not None:
                self.session.rollback()
                logger.error(f"Transaction rolled back due to exception: {exc_val}")
            else:
                self.session.commit()
                logger.info("Transaction committed successfully")
            self.session.close()
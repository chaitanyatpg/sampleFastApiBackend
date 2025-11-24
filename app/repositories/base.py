from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from app.database.oracle import TransactionManager
class BaseRepository(ABC):
    """Abstract base repository class"""
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Any:
        pass
    
    @abstractmethod
    def get_by_id(self, id: Any) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_all(self) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def update(self, id: Any, data: Dict[str, Any]) -> bool:
        pass
    
    @abstractmethod
    def delete(self, id: Any) -> bool:
        pass


class OracleRepository:
    """Base class for Oracle database operations using pure cx_Oracle"""
    
    def __init__(self, table_name: str):
        self.table_name = table_name
    
    def execute_query(self, query: str, params: Dict[str, Any] = None) -> Any:
        """Execute raw SQL query within a transaction"""
        with TransactionManager() as tx:
            return tx.execute(query, params or {})
    
    def execute_procedure(self, procedure_name: str, params: Dict[str, Any] = None) -> Any:
        """Execute stored procedure within a transaction"""
        param_list = ', '.join([f":{key}" for key in (params or {}).keys()])
        call_stmt = f"BEGIN {procedure_name}({param_list}); END;"
        with TransactionManager() as tx:
            tx.cursor.execute(call_stmt, params or {})



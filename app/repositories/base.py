from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session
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
    """Base class for Oracle database operations"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def execute_query(self, query: str, params: Dict[str, Any] = None) -> Any:
        """Execute raw SQL query"""
        return self.session.execute(text(query), params or {})
    
    def execute_procedure(self, procedure_name: str, params: Dict[str, Any] = None) -> Any:
        """Execute stored procedure"""
        param_list = ', '.join([f":{key}" for key in (params or {}).keys()])
        call_stmt = f"BEGIN {procedure_name}({param_list}); END;"
        return self.session.execute(text(call_stmt), params or {})
    
    def commit(self):
        """Commit transaction"""
        self.session.commit()
    
    def rollback(self):
        """Rollback transaction"""
        self.session.rollback()



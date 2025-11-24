from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import date


class MarginAccountSummaryBase(BaseModel):
    header_account_id: str = Field(..., max_length=50, description="Account header ID")
    margin_center: str = Field(..., max_length=20, description="Margin center identifier")
    business_date: str = Field(..., description="Business date in YYYYMMDD format (e.g., 20241123)")
    
    @validator('business_date')
    def validate_business_date(cls, v):
        if len(v) != 8 or not v.isdigit():
            raise ValueError("business_date must be in YYYYMMDD format (e.g., 20241123)")
        
        try:
            # Validate it's a real date
            date(int(v[:4]), int(v[4:6]), int(v[6:8]))
            return v
        except ValueError:
            raise ValueError("Invalid date. Use valid YYYYMMDD format (e.g., 20241123)")


class MarginAccountSummaryCreate(MarginAccountSummaryBase):
    pass


class MarginAccountSummaryUpdate(BaseModel):
    header_account_id: Optional[str] = Field(None, max_length=50, description="Account header ID")
    margin_center: Optional[str] = Field(None, max_length=20, description="Margin center identifier") 
    business_date: Optional[str] = Field(None, description="Business date in YYYYMMDD format (e.g., 20241123)")
    
    @validator('business_date')
    def validate_business_date(cls, v):
        if v is None:
            return v
        if len(v) != 8 or not v.isdigit():
            raise ValueError("business_date must be in YYYYMMDD format (e.g., 20241123)")
        
        try:
            # Validate it's a real date
            date(int(v[:4]), int(v[4:6]), int(v[6:8]))
            return v
        except ValueError:
            raise ValueError("Invalid date. Use valid YYYYMMDD format (e.g., 20241123)")


class MarginAccountSummaryResponse(BaseModel):
    id: int = Field(..., description="Primary key ID")
    header_account_id: str = Field(..., max_length=50, description="Account header ID")
    margin_center: str = Field(..., max_length=20, description="Margin center identifier")
    business_date: str = Field(..., description="Business date in YYYYMMDD format (e.g., 20241123)")

    class Config:
        from_attributes = True
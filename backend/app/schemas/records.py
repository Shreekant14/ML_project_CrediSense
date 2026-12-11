from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, date

class ApplicantCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str | None = None
    phone: str | None = Field(default=None, max_length=30)
    date_of_birth: date | None = None
    employment_type: str | None = Field(default=None, max_length=50)
    employment_years: int | None = Field(default=None, ge=0, le=80)

class ApplicantUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, max_length=30)
    date_of_birth: date | None = None
    employment_type: str | None = Field(default=None, max_length=50)
    employment_years: int | None = Field(default=None, ge=0, le=80)

class ApplicantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int | None
    full_name: str | None
    phone: str | None
    date_of_birth: date | None
    employment_type: str | None
    employment_years: int | None
    is_archived: bool
    created_at: datetime
    email: str | None = None

class ApplicationCreate(BaseModel):
    applicant_id: int
    loan_amount: float = Field(gt=0, le=100_000_000)
    annual_income: float = Field(gt=0, le=100_000_000)
    loan_term_months: int = Field(ge=1, le=600)
    purpose: str = Field(min_length=2, max_length=80)
    monthly_debt: float = Field(default=0, ge=0)
    credit_score: int | None = Field(default=None, ge=300, le=850)

class ApplicationStatusUpdate(BaseModel):
    status: str
    notes: str | None = None

class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    applicant_id: int
    loan_amount: float
    annual_income: float
    loan_term_months: int
    purpose: str
    monthly_debt: float
    credit_score: int | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime

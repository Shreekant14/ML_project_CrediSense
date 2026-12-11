from pydantic import BaseModel, ConfigDict, Field

class DistressPredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)
    RevolvingUtilizationOfUnsecuredLines: float = Field(ge=0, le=100000)
    age: int = Field(ge=18, le=120)
    NumberOfTime30_59DaysPastDueNotWorse: int = Field(ge=0, le=1000, alias="NumberOfTime30-59DaysPastDueNotWorse")
    DebtRatio: float = Field(ge=0, le=100000)
    MonthlyIncome: float | None = Field(default=None, ge=0, le=1000000000)
    NumberOfOpenCreditLinesAndLoans: int = Field(ge=0, le=1000)
    NumberOfTimes90DaysLate: int = Field(ge=0, le=1000)
    NumberRealEstateLoansOrLines: int = Field(ge=0, le=1000)
    NumberOfTime60_89DaysPastDueNotWorse: int = Field(ge=0, le=1000, alias="NumberOfTime60-89DaysPastDueNotWorse")
    NumberOfDependents: float | None = Field(default=None, ge=0, le=100)
    application_id: int | None = Field(default=None, ge=1)

class PredictionOut(BaseModel):
    id: int
    distress_probability: float
    predicted_class: int
    model_algorithm: str
    model_version: str
    target: str = "SeriousDlqin2yrs"
    target_meaning: str = "Serious delinquency within the dataset's two-year observation period"
    disclaimer: str = "Educational decision-support estimate only; not a loan default probability, credit decision, or lending recommendation."
    created_at: str | None = None

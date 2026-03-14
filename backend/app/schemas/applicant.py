from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApplicantBase(BaseModel):
    phone: str = Field(min_length=5, max_length=32)
    address: str = Field(min_length=5, max_length=255)
    age: int = Field(ge=18, le=100)
    dependents_count: int = Field(ge=0, le=20)
    employment_status: str = Field(min_length=2, max_length=64)


class ApplicantCreate(ApplicantBase):
    pass


class ApplicantUpdate(BaseModel):
    phone: str | None = Field(default=None, min_length=5, max_length=32)
    address: str | None = Field(default=None, min_length=5, max_length=255)
    age: int | None = Field(default=None, ge=18, le=100)
    dependents_count: int | None = Field(default=None, ge=0, le=20)
    employment_status: str | None = Field(default=None, min_length=2, max_length=64)


class ApplicantResponse(ApplicantBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import DocumentType


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    document_type: DocumentType
    original_filename: str
    stored_filename: str
    content_type: str
    application_line_key: str
    is_signed: bool
    created_at: datetime

from pydantic import BaseModel, ConfigDict, Field


class FeedbackIn(BaseModel):
    employee_name: str = Field(min_length=1)
    department: str = Field(min_length=1)
    feedback_category: str = Field(min_length=1)
    rating: int = Field(ge=1, le=5)
    comments: str = Field(min_length=1)


class FeedbackChanges(BaseModel):
    rating: int = Field(ge=1, le=5)
    comments: str = Field(min_length=1)


class FeedbackOut(FeedbackIn):
    model_config = ConfigDict(from_attributes=True)

    feedback_id: int

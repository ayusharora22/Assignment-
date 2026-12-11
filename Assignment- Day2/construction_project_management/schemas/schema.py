from pydantic import BaseModel, ConfigDict, Field


class ProjectIn(BaseModel):
    project_name: str = Field(min_length=1)
    location: str = Field(min_length=1)
    project_manager: str = Field(min_length=1)
    budget: float = Field(gt=0)
    completion_percentage: int = Field(ge=0, le=100)


class ProjectOut(ProjectIn):
    model_config = ConfigDict(from_attributes=True)

    project_id: int

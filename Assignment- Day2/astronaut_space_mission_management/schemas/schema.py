from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MissionIn(BaseModel):
    astronaut_name: str = Field(min_length=1)
    mission_name: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    mission_duration: int = Field(gt=0)
    mission_status: Literal["Planned", "Active", "Completed"]


class MissionOut(MissionIn):
    model_config = ConfigDict(from_attributes=True)

    mission_id: int

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class AsteroidRecord(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        allow_inf_nan=False,
    )

    des: str = Field(min_length=1)
    orbit_id: Optional[int] = None
    jd: float
    cd: datetime
    dist: float = Field(gt=0)
    dist_min: Optional[float] = Field(default=None, gt=0)
    dist_max: Optional[float] = Field(default=None, gt=0)
    v_rel: float = Field(gt=0)
    v_inf: Optional[float] = Field(default=None, gt=0)
    t_sigma_f: Optional[str] = None
    h: Optional[float] = Field(default=None, gt=0)
    diameter: Optional[float] = Field(default=None, gt=0)
    diameter_sigma: Optional[float] = Field(default=None, gt=0)
    fullname: Optional[str] = None

    @field_validator("des")
    @classmethod
    def validate_designation(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Asteroid designation cannot be empty")
        return value

    @field_validator("cd")
    @classmethod
    def validate_date(cls, value: datetime) -> datetime:
        if value < datetime(2024, 1, 1) or value > datetime(2025, 12, 31, 23, 59, 59):
            raise ValueError("Date must be between 2024 and 2025")
        return value

    @model_validator(mode="after")
    def validate_distance_range(self) -> "AsteroidRecord":
        if self.dist_min is not None and self.dist_min > self.dist:
            raise ValueError("Minimum distance cannot exceed distance")

        if self.dist_max is not None and self.dist_max < self.dist:
            raise ValueError("Maximum distance cannot be smaller than distance")

        return self

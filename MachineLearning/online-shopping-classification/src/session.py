"""Validate the session summaries accepted by both serving interfaces."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.features import COUNTS

Count = Annotated[int, Field(ge=0, strict=True)]
Duration = Annotated[float, Field(ge=0, allow_inf_nan=False, strict=True)]
Rate = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False, strict=True)]
CategoryCode = Annotated[int, Field(ge=1, strict=True)]


class Session(BaseModel):
    model_config = ConfigDict(extra="forbid")

    Administrative: Count
    Informational: Count
    ProductRelated: Count
    Administrative_Duration: Duration
    Informational_Duration: Duration
    ProductRelated_Duration: Duration
    BounceRates: Rate
    ExitRates: Rate
    SpecialDay: Rate
    Month: Literal["Jan", "Feb", "Mar", "Apr", "May", "June", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    OperatingSystems: CategoryCode
    Browser: CategoryCode
    Region: CategoryCode
    TrafficType: CategoryCode
    VisitorType: Literal["New_Visitor", "Returning_Visitor", "Other"]
    Weekend: Annotated[bool, Field(strict=True)]

    @model_validator(mode="after")
    def validate_page_durations(self):
        for field in COUNTS:
            if getattr(self, field) == 0 and getattr(self, f"{field}_Duration") > 0:
                raise ValueError(f"{field}_Duration requires a positive {field} count")
        return self

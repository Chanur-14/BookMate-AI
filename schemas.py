
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Literal
from datetime import date
import re


class Booking(BaseModel):

    passenger_name: str = Field(
        description="Name of the passenger"
    )

    email: str = Field(
        description="Passenger email address"
    )

    transport_type: Literal["bus", "train", "flight"]

    source: str
    destination: str

    travel_date: date

    seats: int = Field(
        ge=1,
        le=6,
        description="Number of seats"
    )

    @field_validator("passenger_name")
    @classmethod
    def validate_passenger_name(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("Passenger name cannot be empty.")

        if not any(char.isalpha() for char in value):
            raise ValueError("Passenger name must contain letters.")

        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):

        value = value.strip()

        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

        if not re.fullmatch(pattern, value):
            raise ValueError("Please enter a valid email address.")

        return value

    @field_validator("travel_date")
    @classmethod
    def validate_travel_date(cls, value):

        if value < date.today():
            raise ValueError("Travel date cannot be in the past.")

        return value

    @model_validator(mode="after")
    def validate_route(self):

        if self.source.strip().lower() == self.destination.strip().lower():
            raise ValueError("Source and destination cannot be the same.")

        return self

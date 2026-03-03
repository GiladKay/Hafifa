from datetime import date

from sqlmodel import Field, SQLModel

class StatsBase(SQLModel):
    city: str 
    date: date
    pm25: int = Field(validation_alias="PM2.5")
    no2: int = Field(validation_alias="NO2")
    co2: int= Field(validation_alias="CO2")
    
class Stats(StatsBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    aqi: float
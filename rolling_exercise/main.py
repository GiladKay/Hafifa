import csv
from datetime import date
import io
from typing import Any

from fastapi import FastAPI, HTTPException, UploadFile

from fastapi import Depends, FastAPI
from fastapi.concurrency import asynccontextmanager
from pydantic import ValidationError
from sqlmodel import SQLModel, Session, and_, select
from db.connection import get_session, engine
from calculate_aqi import calculate_aqi
from logger import logger
from schemas.alerts import Alert
from schemas.stats import Stats, StatsBase


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    print("Database tables created!")

    yield  # The app is now running...

    print("Cleaning up resources...")


app = FastAPI(lifespan=lifespan)


@app.post("/upload/")
async def upload_air_quality_data(
    file: UploadFile, session: Session = Depends(get_session)
):
    contents = file.file.read()
    stream = io.StringIO(contents.decode("utf-8"))
    reader = csv.DictReader(stream)

    valid_stats: list[StatsBase] = []
    invalid_stats: list[Any] = []

    for row_number, row in enumerate(reader):
        try:
            validated_row = StatsBase.model_validate(row)
            valid_stats.append(validated_row)
        except ValidationError as e:
            logger.error(
                f"Failed to insert csv row: {e.errors()}. attempted to insert {row}",
                {"row data": row, "error": e.errors()},
            )
            invalid_stats.append(
                {"row number": row_number, "value": row, "error": e.errors()}
            )

    with_aqi = [
        Stats(**row.model_dump(), aqi=calculate_aqi(row.pm25, row.no2, row.co2)[0])
        for row in valid_stats
    ]
    alerts = [
        Alert(city=row.city, date=row.date, aqi=row.aqi)
        for row in with_aqi
        if row.aqi > 300
    ]

    session.add_all(alerts)
    session.add_all(with_aqi)
    session.commit()

    return {"invalid_stats": invalid_stats}


@app.get("/time/")
async def get_quality_in_time_range(
    start_date: date, end_date: date, session: Session = Depends(get_session)
):
    if start_date > end_date:
        raise HTTPException(
            status_code=400, detail=f"start date must be prior to end date"
        )
    query = select(Stats).where(and_(Stats.date >= start_date, Stats.date < end_date))
    return session.exec(query).all()


@app.get("/city/")
async def get_quality_by_city(city: str, session: Session = Depends(get_session)):
    query = select(
        Stats.city, Stats.date, Stats.pm25, Stats.co2, Stats.no2, Stats.aqi
    ).where(Stats.city == city)
    return session.exec(query).mappings().all()


@app.get("/aqi/city")
async def get_aqi_by_city(city: str, session: Session = Depends(get_session)):
    query = select(Stats.date, Stats.aqi).where(Stats.city == city)
    return session.exec(query).mappings().all()

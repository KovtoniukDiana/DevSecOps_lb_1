"""HTTP API клініки «Драконяча клініка»."""

import asyncio
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from dragon_clinic.dosage import calculate_dose_mg

app = FastAPI(title="Драконяча клініка")

# Імітація повільного запису в журнал аудиту на віддаленому сховищі
# для експерименту з навантаженням. За замовчуванням вимкнено.
AUDIT_DELAY_MS = int(os.environ.get("AUDIT_DELAY_MS", "0"))


async def write_audit(event: str) -> None:
    if AUDIT_DELAY_MS:
        await asyncio.sleep(AUDIT_DELAY_MS / 1000)   # неблокувальне очікування


class DoseRequest(BaseModel):
    species: Literal["fire", "ice"]
    weight_kg: float = Field(allow_inf_nan=False)   # діапазон ваги перевіряє бізнес-логіка (400)
    age_months: int = Field(ge=0)


class DoseResponse(BaseModel):
    dose_mg: float


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/dose", response_model=DoseResponse)
async def dose(req: DoseRequest) -> DoseResponse:
    try:
        dose_mg = calculate_dose_mg(req.species, req.weight_kg, req.age_months)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    await write_audit(f"dose calculated: {dose_mg}")
    return DoseResponse(dose_mg=dose_mg)

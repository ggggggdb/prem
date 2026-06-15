from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List

app = FastAPI(title="Bonus Calculation Service")

class BonusRequest(BaseModel):
    hours_actual: float = Field(..., gt=0)
    hours_plan: float = Field(..., gt=0)
    grades: List[int] = Field(..., min_items=5, max_items=5)
    weights: List[float] = Field(..., min_items=5, max_items=5)
    base_rate: float = Field(100.0, gt=0)

class BonusResponse(BaseModel):
    bonus: float
    hour_coefficient: float
    avg_grade: float

@app.post("/calculate/bonus", response_model=BonusResponse)
def calculate_bonus(req: BonusRequest):
    if any(g < 1 or g > 10 for g in req.grades):
        raise HTTPException(400, "Оценки должны быть от 1 до 10")
    if any(w < 0.1 or w > 1.0 for w in req.weights):
        raise HTTPException(400, "Веса должны быть от 0.1 до 1")
    if req.hours_plan <= 0:
        raise HTTPException(400, "Плановая норма часов должна быть > 0")

    hour_coeff = min(req.hours_actual / req.hours_plan, 1.5)
    weighted_sum = sum(g * w for g, w in zip(req.grades, req.weights))
    weight_sum = sum(req.weights)
    avg_grade = weighted_sum / weight_sum if weight_sum > 0 else 0.0
    bonus = req.hours_actual * hour_coeff * avg_grade * req.base_rate

    return BonusResponse(bonus=bonus, hour_coefficient=hour_coeff, avg_grade=avg_grade)

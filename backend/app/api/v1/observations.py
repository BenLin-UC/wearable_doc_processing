from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Observation
from app.schemas.observation import ObservationResponse
from typing import List, Optional

router = APIRouter()


@router.get("/observations", response_model=List[ObservationResponse])
async def get_observations(
    project_id: Optional[int] = None,
    type: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get observations with optional filtering"""
    query = db.query(Observation)

    if project_id:
        query = query.filter(Observation.project_id == project_id)
    if type:
        query = query.filter(Observation.type == type)
    if status:
        query = query.filter(Observation.status == status)

    observations = query.offset(skip).limit(limit).all()
    return observations


@router.get("/observations/{observation_id}", response_model=ObservationResponse)
async def get_observation(observation_id: int, db: Session = Depends(get_db)):
    """Get single observation by ID"""
    observation = db.query(Observation).filter(Observation.id == observation_id).first()
    if not observation:
        raise HTTPException(status_code=404, detail="Observation not found")
    return observation

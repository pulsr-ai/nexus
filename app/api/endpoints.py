from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.db.base import get_db
from app.models import (
    Endpoint, EndpointProperty, EndpointFilter, EndpointOrder, EndpointJoin
)
from app.core.schemas import (
    EndpointCreate, EndpointResponse,
    EndpointPropertyCreate, EndpointPropertyResponse,
    EndpointFilterCreate, EndpointFilterResponse,
    EndpointOrderCreate, EndpointOrderResponse,
    EndpointJoinCreate, EndpointJoinResponse
)

router = APIRouter(prefix="/api/endpoints", tags=["endpoints"])


@router.post("/", response_model=EndpointResponse)
def create_endpoint(endpoint: EndpointCreate, db: Session = Depends(get_db)):
    db_endpoint = Endpoint(**endpoint.dict())
    db.add(db_endpoint)
    db.commit()
    db.refresh(db_endpoint)
    return db_endpoint


@router.get("/", response_model=List[EndpointResponse])
def list_endpoints(enabled: bool = None, db: Session = Depends(get_db)):
    query = db.query(Endpoint)
    if enabled is not None:
        query = query.filter(Endpoint.enabled == enabled)
    return query.all()


@router.get("/{id}", response_model=EndpointResponse)
def get_endpoint(id: UUID, db: Session = Depends(get_db)):
    endpoint = db.query(Endpoint).filter(Endpoint.id == id).first()
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return endpoint


@router.put("/{id}", response_model=EndpointResponse)
def update_endpoint(id: UUID, endpoint: EndpointCreate, db: Session = Depends(get_db)):
    db_endpoint = db.query(Endpoint).filter(Endpoint.id == id).first()
    if not db_endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    
    for field, value in endpoint.dict().items():
        setattr(db_endpoint, field, value)
    
    db.commit()
    db.refresh(db_endpoint)
    return db_endpoint


@router.delete("/{id}")
def delete_endpoint(id: UUID, db: Session = Depends(get_db)):
    db_endpoint = db.query(Endpoint).filter(Endpoint.id == id).first()
    if not db_endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    
    db.delete(db_endpoint)
    db.commit()
    return {"status": "deleted"}


@router.post("/properties", response_model=EndpointPropertyResponse)
def create_endpoint_property(property: EndpointPropertyCreate, db: Session = Depends(get_db)):
    db_property = EndpointProperty(**property.dict())
    db.add(db_property)
    db.commit()
    db.refresh(db_property)
    return db_property


@router.get("/properties", response_model=List[EndpointPropertyResponse])
def list_endpoint_properties(endpoint_id: UUID = None, db: Session = Depends(get_db)):
    query = db.query(EndpointProperty)
    if endpoint_id:
        query = query.filter(EndpointProperty.endpoint_id == endpoint_id)
    return query.all()


@router.delete("/properties/{id}")
def delete_endpoint_property(id: UUID, db: Session = Depends(get_db)):
    db_property = db.query(EndpointProperty).filter(EndpointProperty.id == id).first()
    if not db_property:
        raise HTTPException(status_code=404, detail="Endpoint property not found")
    
    db.delete(db_property)
    db.commit()
    return {"status": "deleted"}


@router.post("/filters", response_model=EndpointFilterResponse)
def create_endpoint_filter(filter: EndpointFilterCreate, db: Session = Depends(get_db)):
    db_filter = EndpointFilter(**filter.dict())
    db.add(db_filter)
    db.commit()
    db.refresh(db_filter)
    return db_filter


@router.get("/filters", response_model=List[EndpointFilterResponse])
def list_endpoint_filters(endpoint_id: UUID = None, db: Session = Depends(get_db)):
    query = db.query(EndpointFilter)
    if endpoint_id:
        query = query.filter(EndpointFilter.endpoint_id == endpoint_id)
    return query.all()


@router.delete("/filters/{id}")
def delete_endpoint_filter(id: UUID, db: Session = Depends(get_db)):
    db_filter = db.query(EndpointFilter).filter(EndpointFilter.id == id).first()
    if not db_filter:
        raise HTTPException(status_code=404, detail="Endpoint filter not found")
    
    db.delete(db_filter)
    db.commit()
    return {"status": "deleted"}


@router.post("/orders", response_model=EndpointOrderResponse)
def create_endpoint_order(order: EndpointOrderCreate, db: Session = Depends(get_db)):
    db_order = EndpointOrder(**order.dict())
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order


@router.get("/orders", response_model=List[EndpointOrderResponse])
def list_endpoint_orders(endpoint_id: UUID = None, db: Session = Depends(get_db)):
    query = db.query(EndpointOrder)
    if endpoint_id:
        query = query.filter(EndpointOrder.endpoint_id == endpoint_id)
    return query.all()


@router.delete("/orders/{id}")
def delete_endpoint_order(id: UUID, db: Session = Depends(get_db)):
    db_order = db.query(EndpointOrder).filter(EndpointOrder.id == id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Endpoint order not found")
    
    db.delete(db_order)
    db.commit()
    return {"status": "deleted"}


@router.post("/joins", response_model=EndpointJoinResponse)
def create_endpoint_join(join: EndpointJoinCreate, db: Session = Depends(get_db)):
    db_join = EndpointJoin(**join.dict())
    db.add(db_join)
    db.commit()
    db.refresh(db_join)
    return db_join


@router.get("/joins", response_model=List[EndpointJoinResponse])
def list_endpoint_joins(endpoint_id: UUID = None, db: Session = Depends(get_db)):
    query = db.query(EndpointJoin)
    if endpoint_id:
        query = query.filter(EndpointJoin.endpoint_id == endpoint_id)
    return query.all()


@router.delete("/joins/{id}")
def delete_endpoint_join(id: UUID, db: Session = Depends(get_db)):
    db_join = db.query(EndpointJoin).filter(EndpointJoin.id == id).first()
    if not db_join:
        raise HTTPException(status_code=404, detail="Endpoint join not found")
    
    db.delete(db_join)
    db.commit()
    return {"status": "deleted"}
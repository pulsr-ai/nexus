from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.db.base import get_db
from app.models import (
    DataSource, Concept, Property, Relationship, ConceptQuery
)
from app.core.schemas import (
    DataSourceCreate, DataSourceResponse,
    ConceptCreate, ConceptResponse,
    PropertyCreate, PropertyResponse,
    RelationshipCreate, RelationshipResponse,
    ConceptQueryCreate, ConceptQueryResponse
)

router = APIRouter(prefix="/api/ontology", tags=["ontology"])


@router.post("/data-sources", response_model=DataSourceResponse)
def create_data_source(data_source: DataSourceCreate, db: Session = Depends(get_db)):
    db_data_source = DataSource(**data_source.dict())
    db.add(db_data_source)
    db.commit()
    db.refresh(db_data_source)
    return db_data_source


@router.get("/data-sources", response_model=List[DataSourceResponse])
def list_data_sources(db: Session = Depends(get_db)):
    return db.query(DataSource).all()


@router.get("/data-sources/{id}", response_model=DataSourceResponse)
def get_data_source(id: UUID, db: Session = Depends(get_db)):
    data_source = db.query(DataSource).filter(DataSource.id == id).first()
    if not data_source:
        raise HTTPException(status_code=404, detail="Data source not found")
    return data_source


@router.post("/concepts", response_model=ConceptResponse)
def create_concept(concept: ConceptCreate, db: Session = Depends(get_db)):
    db_concept = Concept(**concept.dict())
    db.add(db_concept)
    db.commit()
    db.refresh(db_concept)
    return db_concept


@router.get("/concepts", response_model=List[ConceptResponse])
def list_concepts(namespace: str = None, db: Session = Depends(get_db)):
    query = db.query(Concept)
    if namespace:
        query = query.filter(Concept.namespace == namespace)
    return query.all()


@router.get("/concepts/{id}", response_model=ConceptResponse)
def get_concept(id: UUID, db: Session = Depends(get_db)):
    concept = db.query(Concept).filter(Concept.id == id).first()
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    return concept


@router.put("/concepts/{id}", response_model=ConceptResponse)
def update_concept(id: UUID, concept: ConceptCreate, db: Session = Depends(get_db)):
    db_concept = db.query(Concept).filter(Concept.id == id).first()
    if not db_concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    
    for field, value in concept.dict().items():
        setattr(db_concept, field, value)
    
    db.commit()
    db.refresh(db_concept)
    return db_concept


@router.delete("/concepts/{id}")
def delete_concept(id: UUID, db: Session = Depends(get_db)):
    db_concept = db.query(Concept).filter(Concept.id == id).first()
    if not db_concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    
    db.delete(db_concept)
    db.commit()
    return {"status": "deleted"}


@router.post("/properties", response_model=PropertyResponse)
def create_property(property: PropertyCreate, db: Session = Depends(get_db)):
    db_property = Property(**property.dict())
    db.add(db_property)
    db.commit()
    db.refresh(db_property)
    return db_property


@router.get("/properties", response_model=List[PropertyResponse])
def list_properties(concept_id: UUID = None, db: Session = Depends(get_db)):
    query = db.query(Property)
    if concept_id:
        query = query.filter(Property.concept_id == concept_id)
    return query.all()


@router.get("/properties/{id}", response_model=PropertyResponse)
def get_property(id: UUID, db: Session = Depends(get_db)):
    property = db.query(Property).filter(Property.id == id).first()
    if not property:
        raise HTTPException(status_code=404, detail="Property not found")
    return property


@router.put("/properties/{id}", response_model=PropertyResponse)
def update_property(id: UUID, property: PropertyCreate, db: Session = Depends(get_db)):
    db_property = db.query(Property).filter(Property.id == id).first()
    if not db_property:
        raise HTTPException(status_code=404, detail="Property not found")
    
    for field, value in property.dict().items():
        setattr(db_property, field, value)
    
    db.commit()
    db.refresh(db_property)
    return db_property


@router.delete("/properties/{id}")
def delete_property(id: UUID, db: Session = Depends(get_db)):
    db_property = db.query(Property).filter(Property.id == id).first()
    if not db_property:
        raise HTTPException(status_code=404, detail="Property not found")
    
    db.delete(db_property)
    db.commit()
    return {"status": "deleted"}


@router.post("/relationships", response_model=RelationshipResponse)
def create_relationship(relationship: RelationshipCreate, db: Session = Depends(get_db)):
    db_relationship = Relationship(**relationship.dict())
    db.add(db_relationship)
    db.commit()
    db.refresh(db_relationship)
    return db_relationship


@router.get("/relationships", response_model=List[RelationshipResponse])
def list_relationships(concept_id: UUID = None, db: Session = Depends(get_db)):
    query = db.query(Relationship)
    if concept_id:
        query = query.filter(
            (Relationship.from_concept_id == concept_id) |
            (Relationship.to_concept_id == concept_id)
        )
    return query.all()


@router.get("/relationships/{id}", response_model=RelationshipResponse)
def get_relationship(id: UUID, db: Session = Depends(get_db)):
    relationship = db.query(Relationship).filter(Relationship.id == id).first()
    if not relationship:
        raise HTTPException(status_code=404, detail="Relationship not found")
    return relationship


@router.delete("/relationships/{id}")
def delete_relationship(id: UUID, db: Session = Depends(get_db)):
    db_relationship = db.query(Relationship).filter(Relationship.id == id).first()
    if not db_relationship:
        raise HTTPException(status_code=404, detail="Relationship not found")
    
    db.delete(db_relationship)
    db.commit()
    return {"status": "deleted"}


@router.post("/concept-queries", response_model=ConceptQueryResponse)
def create_concept_query(concept_query: ConceptQueryCreate, db: Session = Depends(get_db)):
    existing = db.query(ConceptQuery).filter(ConceptQuery.concept_id == concept_query.concept_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Concept already has a query defined")
    
    db_concept_query = ConceptQuery(**concept_query.dict())
    db.add(db_concept_query)
    db.commit()
    db.refresh(db_concept_query)
    return db_concept_query


@router.get("/concept-queries", response_model=List[ConceptQueryResponse])
def list_concept_queries(db: Session = Depends(get_db)):
    return db.query(ConceptQuery).all()


@router.get("/concept-queries/{id}", response_model=ConceptQueryResponse)
def get_concept_query(id: UUID, db: Session = Depends(get_db)):
    concept_query = db.query(ConceptQuery).filter(ConceptQuery.id == id).first()
    if not concept_query:
        raise HTTPException(status_code=404, detail="Concept query not found")
    return concept_query


@router.put("/concept-queries/{id}", response_model=ConceptQueryResponse)
def update_concept_query(id: UUID, concept_query: ConceptQueryCreate, db: Session = Depends(get_db)):
    db_concept_query = db.query(ConceptQuery).filter(ConceptQuery.id == id).first()
    if not db_concept_query:
        raise HTTPException(status_code=404, detail="Concept query not found")
    
    for field, value in concept_query.dict().items():
        setattr(db_concept_query, field, value)
    
    db.commit()
    db.refresh(db_concept_query)
    return db_concept_query


@router.delete("/concept-queries/{id}")
def delete_concept_query(id: UUID, db: Session = Depends(get_db)):
    db_concept_query = db.query(ConceptQuery).filter(ConceptQuery.id == id).first()
    if not db_concept_query:
        raise HTTPException(status_code=404, detail="Concept query not found")
    
    db.delete(db_concept_query)
    db.commit()
    return {"status": "deleted"}
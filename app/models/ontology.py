from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum
from datetime import datetime
from app.db.base import Base


class DataType(enum.Enum):
    STRING = "STRING"
    INT = "INT"
    DECIMAL = "DECIMAL"
    BOOL = "BOOL"
    DATETIME = "DATETIME"


class Cardinality(enum.Enum):
    ONE_TO_ONE = "1-1"
    ONE_TO_MANY = "1-many"
    MANY_TO_ONE = "many-1"
    MANY_TO_MANY = "many-many"


class DataSource(Base):
    __tablename__ = "data_sources"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(Text, nullable=False)
    type = Column(Text, nullable=False)  # postgres, snowflake, bigquery
    conn_secret_ref = Column(Text, nullable=False)
    default_database = Column(Text)
    default_schema = Column(Text)
    
    concept_queries = relationship("ConceptQuery", back_populates="data_source")


class Concept(Base):
    __tablename__ = "concept"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    namespace = Column(Text, nullable=False)
    name = Column(Text, nullable=False)
    display_name = Column(Text)
    description = Column(Text)
    is_virtual = Column(Boolean, default=False)
    
    properties = relationship("Property", back_populates="concept", cascade="all, delete-orphan")
    concept_query = relationship("ConceptQuery", back_populates="concept", uselist=False, cascade="all, delete-orphan")
    relationships_from = relationship("Relationship", foreign_keys="Relationship.from_concept_id", back_populates="from_concept")
    relationships_to = relationship("Relationship", foreign_keys="Relationship.to_concept_id", back_populates="to_concept")
    endpoints = relationship("Endpoint", back_populates="subject_concept")


class Property(Base):
    __tablename__ = "property"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    concept_id = Column(UUID(as_uuid=True), ForeignKey("concept.id"), nullable=False)
    name = Column(Text, nullable=False)
    display_name = Column(Text)
    description = Column(Text)
    data_type = Column(Enum(DataType), nullable=False)
    is_identifier = Column(Boolean, default=False)
    
    concept = relationship("Concept", back_populates="properties")
    relationships_from = relationship("Relationship", foreign_keys="Relationship.from_property_id")
    relationships_to = relationship("Relationship", foreign_keys="Relationship.to_property_id")


class Relationship(Base):
    __tablename__ = "relationship"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_concept_id = Column(UUID(as_uuid=True), ForeignKey("concept.id"), nullable=False)
    to_concept_id = Column(UUID(as_uuid=True), ForeignKey("concept.id"), nullable=False)
    name = Column(Text, nullable=False)
    cardinality = Column(Enum(Cardinality), nullable=False)
    from_property_id = Column(UUID(as_uuid=True), ForeignKey("property.id"), nullable=False)
    to_property_id = Column(UUID(as_uuid=True), ForeignKey("property.id"), nullable=False)
    description = Column(Text)
    
    from_concept = relationship("Concept", foreign_keys=[from_concept_id], back_populates="relationships_from")
    to_concept = relationship("Concept", foreign_keys=[to_concept_id], back_populates="relationships_to")
    from_property = relationship("Property", foreign_keys=[from_property_id])
    to_property = relationship("Property", foreign_keys=[to_property_id])
    endpoint_joins = relationship("EndpointJoin", back_populates="relationship")


class ConceptQuery(Base):
    __tablename__ = "concept_query"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    concept_id = Column(UUID(as_uuid=True), ForeignKey("concept.id"), nullable=False, unique=True)
    data_source_id = Column(UUID(as_uuid=True), ForeignKey("data_sources.id"), nullable=False)
    sql_text = Column(Text, nullable=False)
    validated_at = Column(DateTime)
    
    concept = relationship("Concept", back_populates="concept_query")
    data_source = relationship("DataSource", back_populates="concept_queries")
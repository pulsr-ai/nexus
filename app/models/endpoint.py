from sqlalchemy import Column, String, Boolean, ForeignKey, Integer, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
import enum
from app.db.base import Base


class ResponseFormat(enum.Enum):
    JSON = "JSON"
    CSV = "CSV"
    PARQUET = "PARQUET"


class JoinType(enum.Enum):
    INNER = "inner"
    LEFT = "left"
    RIGHT = "right"


class SortDirection(enum.Enum):
    ASC = "ASC"
    DESC = "DESC"


class FilterOperator(enum.Enum):
    EQ = "="
    NEQ = "!="
    GT = ">"
    GTE = ">="
    LT = "<"
    LTE = "<="
    IN = "IN"
    NOT_IN = "NOT IN"
    LIKE = "LIKE"
    ILIKE = "ILIKE"
    IS_NULL = "IS NULL"
    IS_NOT_NULL = "IS NOT NULL"
    BETWEEN = "BETWEEN"


class Endpoint(Base):
    __tablename__ = "endpoint"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(Text, nullable=False)
    route = Column(Text, nullable=False, unique=True)
    subject_concept_id = Column(UUID(as_uuid=True), ForeignKey("concept.id"), nullable=False)
    response_format = Column(Enum(ResponseFormat), default=ResponseFormat.JSON)
    enabled = Column(Boolean, default=True)
    description = Column(Text)
    limit_default = Column(Integer, default=100)
    
    subject_concept = relationship("Concept", back_populates="endpoints")
    properties = relationship("EndpointProperty", back_populates="endpoint", cascade="all, delete-orphan")
    filters = relationship("EndpointFilter", back_populates="endpoint", cascade="all, delete-orphan")
    orders = relationship("EndpointOrder", back_populates="endpoint", cascade="all, delete-orphan")
    joins = relationship("EndpointJoin", back_populates="endpoint", cascade="all, delete-orphan")


class EndpointProperty(Base):
    __tablename__ = "endpoint_property"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    endpoint_id = Column(UUID(as_uuid=True), ForeignKey("endpoint.id"), nullable=False)
    concept_id = Column(UUID(as_uuid=True), ForeignKey("concept.id"), nullable=False)
    property_id = Column(UUID(as_uuid=True), ForeignKey("property.id"), nullable=False)
    alias = Column(Text)
    aggregation = Column(Text)  # max, avg, count, etc
    include = Column(Boolean, default=True)
    
    endpoint = relationship("Endpoint", back_populates="properties")
    concept = relationship("Concept")
    property = relationship("Property")


class EndpointFilter(Base):
    __tablename__ = "endpoint_filter"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    endpoint_id = Column(UUID(as_uuid=True), ForeignKey("endpoint.id"), nullable=False)
    property_id = Column(UUID(as_uuid=True), ForeignKey("property.id"), nullable=False)
    op = Column(Enum(FilterOperator, native_enum=True, validate_strings=False, values_callable=lambda obj: [e.value for e in obj]), nullable=False)
    param_name = Column(Text, nullable=False)
    required = Column(Boolean, default=False)
    default_value = Column(Text)
    
    endpoint = relationship("Endpoint", back_populates="filters")
    property = relationship("Property")


class EndpointOrder(Base):
    __tablename__ = "endpoint_order"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    endpoint_id = Column(UUID(as_uuid=True), ForeignKey("endpoint.id"), nullable=False)
    property_id = Column(UUID(as_uuid=True), ForeignKey("property.id"), nullable=False)
    direction = Column(Enum(SortDirection), default=SortDirection.ASC)
    priority = Column(Integer, default=0)
    
    endpoint = relationship("Endpoint", back_populates="orders")
    property = relationship("Property")


class EndpointJoin(Base):
    __tablename__ = "endpoint_join"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    endpoint_id = Column(UUID(as_uuid=True), ForeignKey("endpoint.id"), nullable=False)
    relationship_id = Column(UUID(as_uuid=True), ForeignKey("relationship.id"), nullable=False)
    join_type = Column(Enum(JoinType), default=JoinType.INNER)
    
    endpoint = relationship("Endpoint", back_populates="joins")
    relationship = relationship("Relationship", back_populates="endpoint_joins")
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from enum import Enum


class DataType(str, Enum):
    STRING = "STRING"
    INT = "INT"
    DECIMAL = "DECIMAL"
    BOOL = "BOOL"
    DATETIME = "DATETIME"


class Cardinality(str, Enum):
    ONE_TO_ONE = "1-1"
    ONE_TO_MANY = "1-many"
    MANY_TO_ONE = "many-1"
    MANY_TO_MANY = "many-many"


class ResponseFormat(str, Enum):
    JSON = "JSON"
    CSV = "CSV"
    PARQUET = "PARQUET"


class JoinType(str, Enum):
    INNER = "inner"
    LEFT = "left"
    RIGHT = "right"


class SortDirection(str, Enum):
    ASC = "ASC"
    DESC = "DESC"


class FilterOperator(str, Enum):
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


class DataSourceBase(BaseModel):
    name: str
    type: str
    conn_secret_ref: str
    default_database: Optional[str] = None
    default_schema: Optional[str] = None


class DataSourceCreate(DataSourceBase):
    pass


class DataSourceResponse(DataSourceBase):
    id: UUID
    
    class Config:
        from_attributes = True


class ConceptBase(BaseModel):
    namespace: str
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    is_virtual: bool = False


class ConceptCreate(ConceptBase):
    pass


class ConceptResponse(ConceptBase):
    id: UUID
    
    class Config:
        from_attributes = True


class PropertyBase(BaseModel):
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    data_type: DataType
    is_identifier: bool = False


class PropertyCreate(PropertyBase):
    concept_id: UUID


class PropertyResponse(PropertyBase):
    id: UUID
    concept_id: UUID
    
    class Config:
        from_attributes = True


class RelationshipBase(BaseModel):
    name: str
    cardinality: Cardinality
    description: Optional[str] = None


class RelationshipCreate(RelationshipBase):
    from_concept_id: UUID
    to_concept_id: UUID
    from_property_id: UUID
    to_property_id: UUID


class RelationshipResponse(RelationshipBase):
    id: UUID
    from_concept_id: UUID
    to_concept_id: UUID
    from_property_id: UUID
    to_property_id: UUID
    
    class Config:
        from_attributes = True


class ConceptQueryBase(BaseModel):
    sql_text: str
    validated_at: Optional[datetime] = None


class ConceptQueryCreate(ConceptQueryBase):
    concept_id: UUID
    data_source_id: UUID


class ConceptQueryResponse(ConceptQueryBase):
    id: UUID
    concept_id: UUID
    data_source_id: UUID
    
    class Config:
        from_attributes = True


class EndpointBase(BaseModel):
    name: str
    route: str
    response_format: ResponseFormat = ResponseFormat.JSON
    enabled: bool = True
    description: Optional[str] = None
    limit_default: int = 100


class EndpointCreate(EndpointBase):
    subject_concept_id: UUID


class EndpointResponse(EndpointBase):
    id: UUID
    subject_concept_id: UUID
    
    class Config:
        from_attributes = True


class EndpointPropertyBase(BaseModel):
    alias: Optional[str] = None
    aggregation: Optional[str] = None
    include: bool = True


class EndpointPropertyCreate(EndpointPropertyBase):
    endpoint_id: UUID
    concept_id: UUID
    property_id: UUID


class EndpointPropertyResponse(EndpointPropertyBase):
    id: UUID
    endpoint_id: UUID
    concept_id: UUID
    property_id: UUID
    
    class Config:
        from_attributes = True


class EndpointFilterBase(BaseModel):
    op: FilterOperator
    param_name: str
    required: bool = False
    default_value: Optional[str] = None


class EndpointFilterCreate(EndpointFilterBase):
    endpoint_id: UUID
    property_id: UUID


class EndpointFilterResponse(EndpointFilterBase):
    id: UUID
    endpoint_id: UUID
    property_id: UUID
    
    class Config:
        from_attributes = True


class EndpointOrderBase(BaseModel):
    direction: SortDirection = SortDirection.ASC
    priority: int = 0


class EndpointOrderCreate(EndpointOrderBase):
    endpoint_id: UUID
    property_id: UUID


class EndpointOrderResponse(EndpointOrderBase):
    id: UUID
    endpoint_id: UUID
    property_id: UUID
    
    class Config:
        from_attributes = True


class EndpointJoinBase(BaseModel):
    join_type: JoinType = JoinType.INNER


class EndpointJoinCreate(EndpointJoinBase):
    endpoint_id: UUID
    relationship_id: UUID


class EndpointJoinResponse(EndpointJoinBase):
    id: UUID
    endpoint_id: UUID
    relationship_id: UUID
    
    class Config:
        from_attributes = True
from fastapi import APIRouter, Depends, HTTPException, Query as QueryParam, Request
from sqlalchemy.orm import Session
from sqlalchemy import create_engine, text
from typing import Dict, Any, List, Optional
import json
from uuid import UUID

from app.db.base import get_db
from app.models import (
    Endpoint, EndpointProperty, EndpointFilter, EndpointOrder, EndpointJoin,
    Concept, ConceptQuery, Property, Relationship, DataSource
)
from app.models.endpoint import FilterOperator

router = APIRouter(tags=["query"])


class QueryCompiler:
    def __init__(self, db: Session, endpoint: Endpoint):
        self.db = db
        self.endpoint = endpoint
        self.compiled_sql = None
        self.params = {}
        
    def compile(self, request_params: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
        subject_concept = self.endpoint.subject_concept
        concept_query = self.db.query(ConceptQuery).filter(
            ConceptQuery.concept_id == subject_concept.id
        ).first()
        
        if not concept_query:
            raise HTTPException(status_code=400, detail=f"No query defined for concept {subject_concept.name}")
        
        base_query = f"WITH base_query AS ({concept_query.sql_text})"
        
        joins = self._compile_joins()
        
        selected_properties = self._compile_properties()
        
        filters, filter_params = self._compile_filters(request_params)
        self.params.update(filter_params)
        
        order_by = self._compile_order()
        
        limit = request_params.get('limit', self.endpoint.limit_default)
        
        final_query = f"""
        {base_query}
        {joins}
        SELECT {selected_properties}
        FROM base_query
        {filters}
        {order_by}
        LIMIT {limit}
        """
        
        self.compiled_sql = final_query.strip()
        return self.compiled_sql, self.params
    
    def _compile_joins(self) -> str:
        endpoint_joins = self.db.query(EndpointJoin).filter(
            EndpointJoin.endpoint_id == self.endpoint.id
        ).all()
        
        if not endpoint_joins:
            return ""
        
        join_clauses = []
        for idx, ej in enumerate(endpoint_joins):
            relationship = ej.relationship
            target_concept = relationship.to_concept
            
            target_query = self.db.query(ConceptQuery).filter(
                ConceptQuery.concept_id == target_concept.id
            ).first()
            
            if not target_query:
                continue
            
            alias = f"joined_{idx}"
            join_cte = f", {alias} AS ({target_query.sql_text})"
            join_clauses.append(join_cte)
        
        return "".join(join_clauses)
    
    def _compile_properties(self) -> str:
        endpoint_properties = self.db.query(EndpointProperty).filter(
            EndpointProperty.endpoint_id == self.endpoint.id,
            EndpointProperty.include == True
        ).all()
        
        if not endpoint_properties:
            return "*"
        
        property_list = []
        for ep in endpoint_properties:
            property = ep.property
            
            if ep.aggregation:
                property_expr = f"{ep.aggregation}({property.name})"
            else:
                property_expr = property.name
            
            if ep.alias:
                property_expr = f"{property_expr} AS {ep.alias}"
            
            property_list.append(property_expr)
        
        return ", ".join(property_list) if property_list else "*"
    
    def _compile_filters(self, request_params: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
        endpoint_filters = self.db.query(EndpointFilter).filter(
            EndpointFilter.endpoint_id == self.endpoint.id
        ).all()
        
        if not endpoint_filters:
            return "", {}
        
        where_clauses = []
        params = {}
        
        for ef in endpoint_filters:
            param_value = request_params.get(ef.param_name, ef.default_value)
            
            if ef.required and param_value is None:
                raise HTTPException(status_code=400, detail=f"Required parameter {ef.param_name} not provided")
            
            if param_value is not None:
                property = ef.property
                op_value = ef.op.value if hasattr(ef.op, 'value') else ef.op
                
                if ef.op == FilterOperator.IN:
                    if isinstance(param_value, str):
                        param_value = param_value.split(',')
                    placeholders = [f":param_{ef.param_name}_{i}" for i in range(len(param_value))]
                    where_clauses.append(f"{property.name} {op_value} ({', '.join(placeholders)})")
                    for i, val in enumerate(param_value):
                        params[f"param_{ef.param_name}_{i}"] = val
                elif ef.op == FilterOperator.NOT_IN:
                    if isinstance(param_value, str):
                        param_value = param_value.split(',')
                    placeholders = [f":param_{ef.param_name}_{i}" for i in range(len(param_value))]
                    where_clauses.append(f"{property.name} {op_value} ({', '.join(placeholders)})")
                    for i, val in enumerate(param_value):
                        params[f"param_{ef.param_name}_{i}"] = val
                elif ef.op == FilterOperator.BETWEEN:
                    # Expects two values separated by comma
                    if isinstance(param_value, str):
                        values = param_value.split(',')
                        if len(values) != 2:
                            raise HTTPException(status_code=400, detail=f"BETWEEN operator requires exactly 2 values for {ef.param_name}")
                        where_clauses.append(f"{property.name} {op_value} :param_{ef.param_name}_0 AND :param_{ef.param_name}_1")
                        params[f"param_{ef.param_name}_0"] = values[0]
                        params[f"param_{ef.param_name}_1"] = values[1]
                elif ef.op in [FilterOperator.IS_NULL, FilterOperator.IS_NOT_NULL]:
                    # These operators don't need parameters
                    where_clauses.append(f"{property.name} {op_value}")
                else:
                    where_clauses.append(f"{property.name} {op_value} :param_{ef.param_name}")
                    params[f"param_{ef.param_name}"] = param_value
        
        if where_clauses:
            return f"WHERE {' AND '.join(where_clauses)}", params
        
        return "", {}
    
    def _compile_order(self) -> str:
        endpoint_orders = self.db.query(EndpointOrder).filter(
            EndpointOrder.endpoint_id == self.endpoint.id
        ).order_by(EndpointOrder.priority).all()
        
        if not endpoint_orders:
            return ""
        
        order_clauses = []
        for eo in endpoint_orders:
            property = eo.property
            order_clauses.append(f"{property.name} {eo.direction.value}")
        
        if order_clauses:
            return f"ORDER BY {', '.join(order_clauses)}"
        
        return ""


class QueryExecutor:
    def __init__(self, data_source: DataSource):
        self.data_source = data_source
        self.engine = None
        
    def connect(self):
        conn_string = self.data_source.conn_secret_ref
        self.engine = create_engine(conn_string)
        
    def execute(self, sql: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not self.engine:
            self.connect()
        
        with self.engine.connect() as connection:
            result = connection.execute(text(sql), params)
            
            rows = []
            for row in result:
                rows.append(dict(row._mapping))
            
            return rows
    
    def close(self):
        if self.engine:
            self.engine.dispose()


@router.get("/execute/{endpoint_id}")
async def execute_endpoint(
    endpoint_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    limit: Optional[int] = QueryParam(None)
):
    endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id).first()
    
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    
    if not endpoint.enabled:
        raise HTTPException(status_code=403, detail="Endpoint is disabled")
    
    compiler = QueryCompiler(db, endpoint)
    
    request_params = dict(request.query_params)
    if limit:
        request_params['limit'] = limit
    
    try:
        sql, params = compiler.compile(request_params)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Query compilation failed: {str(e)}")
    
    concept_query = db.query(ConceptQuery).filter(
        ConceptQuery.concept_id == endpoint.subject_concept_id
    ).first()
    
    if not concept_query:
        raise HTTPException(status_code=400, detail="No query defined for endpoint's subject concept")
    
    data_source = concept_query.data_source
    
    executor = QueryExecutor(data_source)
    
    try:
        results = executor.execute(sql, params)
        
        if endpoint.response_format.value == "json":
            return {"data": results, "count": len(results)}
        else:
            return results
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query execution failed: {str(e)}")
    finally:
        executor.close()


@router.get("/compile/{endpoint_id}")
async def compile_endpoint(
    endpoint_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    limit: Optional[int] = QueryParam(None)
):
    endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id).first()
    
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    
    compiler = QueryCompiler(db, endpoint)
    
    request_params = dict(request.query_params)
    if limit:
        request_params['limit'] = limit
    
    try:
        sql, params = compiler.compile(request_params)
        return {
            "sql": sql,
            "params": params
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Query compilation failed: {str(e)}")
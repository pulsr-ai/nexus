import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from uuid import uuid4
from datetime import datetime
from sqlalchemy.orm import Session

from app.db.base import SessionLocal, engine, Base
from app.models import (
    DataSource, Concept, Property, Relationship, ConceptQuery,
    Endpoint, EndpointProperty, EndpointFilter, EndpointOrder
)
from app.models.ontology import DataType, Cardinality
from app.models.endpoint import ResponseFormat, SortDirection, FilterOperator


def seed_database():
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        warehouse = DataSource(
            id=uuid4(),
            name="Main Warehouse",
            type="postgres",
            conn_secret_ref="postgresql://user:pass@localhost/warehouse",
            default_database="warehouse",
            default_schema="shopify"
        )
        db.add(warehouse)
        
        cust = Concept(
            id=uuid4(),
            namespace="commerce",
            name="cust",
            display_name="Customer",
            description="Customer entity from Shopify",
            is_virtual=False
        )
        db.add(cust)
        
        cust_email = Property(
            id=uuid4(),
            concept_id=cust.id,
            name="email",
            display_name="Email",
            data_type=DataType.STRING,
            is_identifier=True
        )
        cust_first_name = Property(
            id=uuid4(),
            concept_id=cust.id,
            name="first_name",
            display_name="First Name",
            data_type=DataType.STRING
        )
        cust_last_name = Property(
            id=uuid4(),
            concept_id=cust.id,
            name="last_name",
            display_name="Last Name",
            data_type=DataType.STRING
        )
        db.add_all([cust_email, cust_first_name, cust_last_name])
        
        ord = Concept(
            id=uuid4(),
            namespace="commerce",
            name="ord",
            display_name="Order",
            description="Order entity from Shopify",
            is_virtual=False
        )
        db.add(ord)
        
        ord_id = Property(
            id=uuid4(),
            concept_id=ord.id,
            name="id",
            display_name="Order ID",
            data_type=DataType.STRING,
            is_identifier=True
        )
        ord_email = Property(
            id=uuid4(),
            concept_id=ord.id,
            name="email",
            display_name="Customer Email",
            data_type=DataType.STRING
        )
        ord_total = Property(
            id=uuid4(),
            concept_id=ord.id,
            name="total_price",
            display_name="Total Price",
            data_type=DataType.DECIMAL
        )
        ord_created = Property(
            id=uuid4(),
            concept_id=ord.id,
            name="created_at",
            display_name="Created At",
            data_type=DataType.DATETIME
        )
        db.add_all([ord_id, ord_email, ord_total, ord_created])
        
        caz = Concept(
            id=uuid4(),
            namespace="analytics",
            name="caz",
            display_name="Customer Analytics",
            description="Customer analytics with CLV and segmentation",
            is_virtual=True
        )
        db.add(caz)
        
        caz_email = Property(
            id=uuid4(),
            concept_id=caz.id,
            name="email",
            display_name="Email",
            data_type=DataType.STRING,
            is_identifier=True
        )
        caz_clv = Property(
            id=uuid4(),
            concept_id=caz.id,
            name="clv",
            display_name="Customer Lifetime Value",
            data_type=DataType.DECIMAL
        )
        caz_clv_monthly = Property(
            id=uuid4(),
            concept_id=caz.id,
            name="clv_per_month",
            display_name="CLV Per Month",
            data_type=DataType.DECIMAL
        )
        caz_behavioral = Property(
            id=uuid4(),
            concept_id=caz.id,
            name="behavioral_segment",
            display_name="Behavioral Segment",
            data_type=DataType.STRING
        )
        caz_recency = Property(
            id=uuid4(),
            concept_id=caz.id,
            name="recency_segment",
            display_name="Recency Segment",
            data_type=DataType.STRING
        )
        caz_recency_days = Property(
            id=uuid4(),
            concept_id=caz.id,
            name="recency_days",
            display_name="Days Since Last Order",
            data_type=DataType.INT
        )
        db.add_all([caz_email, caz_clv, caz_clv_monthly, caz_behavioral, caz_recency, caz_recency_days])
        
        cust_ord_rel = Relationship(
            id=uuid4(),
            from_concept_id=cust.id,
            to_concept_id=ord.id,
            name="customer_orders",
            cardinality=Cardinality.ONE_TO_MANY,
            from_property_id=cust_email.id,
            to_property_id=ord_email.id,
            description="Customer to their orders"
        )
        
        cust_caz_rel = Relationship(
            id=uuid4(),
            from_concept_id=cust.id,
            to_concept_id=caz.id,
            name="customer_analytics",
            cardinality=Cardinality.ONE_TO_ONE,
            from_property_id=cust_email.id,
            to_property_id=caz_email.id,
            description="Customer to their analytics"
        )
        db.add_all([cust_ord_rel, cust_caz_rel])
        
        cust_query = ConceptQuery(
            id=uuid4(),
            concept_id=cust.id,
            data_source_id=warehouse.id,
            sql_text="""
                SELECT 
                    email,
                    first_name,
                    last_name
                FROM shopify.customer
            """,
            validated_at=datetime.now()
        )
        
        ord_query = ConceptQuery(
            id=uuid4(),
            concept_id=ord.id,
            data_source_id=warehouse.id,
            sql_text="""
                SELECT 
                    id,
                    email,
                    total_price,
                    created_at
                FROM shopify.order
            """,
            validated_at=datetime.now()
        )
        
        caz_query = ConceptQuery(
            id=uuid4(),
            concept_id=caz.id,
            data_source_id=warehouse.id,
            sql_text="""
                WITH customer_metrics AS (
                    SELECT 
                        email,
                        SUM(total_price) as clv,
                        COUNT(*) as order_count,
                        MAX(created_at) as last_order_date,
                        MIN(created_at) as first_order_date,
                        EXTRACT(DAY FROM NOW() - MAX(created_at)) as recency_days
                    FROM shopify.order
                    GROUP BY email
                ),
                medians AS (
                    SELECT 
                        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY clv) as median_clv,
                        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY order_count) as median_frequency
                    FROM customer_metrics
                )
                SELECT 
                    cm.email,
                    cm.clv,
                    CASE 
                        WHEN cm.first_order_date IS NOT NULL 
                        THEN cm.clv / NULLIF(EXTRACT(MONTH FROM AGE(NOW(), cm.first_order_date)), 0)
                        ELSE 0 
                    END as clv_per_month,
                    CASE
                        WHEN cm.clv > m.median_clv AND cm.order_count > m.median_frequency THEN 'Champion'
                        WHEN cm.clv > m.median_clv AND cm.order_count <= m.median_frequency THEN 'Big Spender'
                        WHEN cm.clv <= m.median_clv AND cm.order_count > m.median_frequency THEN 'Loyal'
                        ELSE 'At Risk'
                    END as behavioral_segment,
                    CASE
                        WHEN cm.recency_days <= 30 THEN 'Active'
                        WHEN cm.recency_days <= 90 THEN 'Cooling'
                        WHEN cm.recency_days <= 180 THEN 'Cold'
                        ELSE 'Lost'
                    END as recency_segment,
                    cm.recency_days
                FROM customer_metrics cm
                CROSS JOIN medians m
            """,
            validated_at=datetime.now()
        )
        db.add_all([cust_query, ord_query, caz_query])
        
        customers_endpoint = Endpoint(
            id=uuid4(),
            name="customers",
            route="/api/customers",
            subject_concept_id=cust.id,
            response_format=ResponseFormat.JSON,
            enabled=True,
            description="List customers",
            limit_default=100
        )
        db.add(customers_endpoint)
        
        db.add_all([
            EndpointProperty(
                endpoint_id=customers_endpoint.id,
                concept_id=cust.id,
                property_id=cust_email.id,
                include=True
            ),
            EndpointProperty(
                endpoint_id=customers_endpoint.id,
                concept_id=cust.id,
                property_id=cust_first_name.id,
                include=True
            ),
            EndpointProperty(
                endpoint_id=customers_endpoint.id,
                concept_id=cust.id,
                property_id=cust_last_name.id,
                include=True
            )
        ])
        
        db.add(EndpointFilter(
            endpoint_id=customers_endpoint.id,
            property_id=cust_email.id,
            op=FilterOperator.EQ,
            param_name="email",
            required=False
        ))
        
        db.add(EndpointOrder(
            endpoint_id=customers_endpoint.id,
            property_id=cust_email.id,
            direction=SortDirection.ASC,
            priority=0
        ))
        
        analytics_endpoint = Endpoint(
            id=uuid4(),
            name="customer_analytics",
            route="/api/customer-analytics",
            subject_concept_id=caz.id,
            response_format=ResponseFormat.JSON,
            enabled=True,
            description="Customer analytics with CLV and segmentation",
            limit_default=100
        )
        db.add(analytics_endpoint)
        
        db.add_all([
            EndpointProperty(
                endpoint_id=analytics_endpoint.id,
                concept_id=caz.id,
                property_id=caz_email.id,
                include=True
            ),
            EndpointProperty(
                endpoint_id=analytics_endpoint.id,
                concept_id=caz.id,
                property_id=caz_clv.id,
                include=True
            ),
            EndpointProperty(
                endpoint_id=analytics_endpoint.id,
                concept_id=caz.id,
                property_id=caz_clv_monthly.id,
                include=True
            ),
            EndpointProperty(
                endpoint_id=analytics_endpoint.id,
                concept_id=caz.id,
                property_id=caz_behavioral.id,
                include=True
            ),
            EndpointProperty(
                endpoint_id=analytics_endpoint.id,
                concept_id=caz.id,
                property_id=caz_recency.id,
                include=True
            )
        ])
        
        db.add_all([
            EndpointFilter(
                endpoint_id=analytics_endpoint.id,
                property_id=caz_behavioral.id,
                op=FilterOperator.IN,
                param_name="segments",
                required=False
            ),
            EndpointFilter(
                endpoint_id=analytics_endpoint.id,
                property_id=caz_recency_days.id,
                op=FilterOperator.LTE,
                param_name="max_recency",
                required=False
            ),
            EndpointFilter(
                endpoint_id=analytics_endpoint.id,
                property_id=caz_clv.id,
                op=FilterOperator.GTE,
                param_name="min_clv",
                required=False
            )
        ])
        
        db.add(EndpointOrder(
            endpoint_id=analytics_endpoint.id,
            property_id=caz_clv_monthly.id,
            direction=SortDirection.DESC,
            priority=0
        ))
        
        db.commit()
        print("✅ Database seeded successfully!")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
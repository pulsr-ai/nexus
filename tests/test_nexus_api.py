import pytest
import requests

BASE_URL = "http://localhost:8000"

class TestNexusAPI:
    """Comprehensive integration tests for the entire NEXUS API"""
    
    # Class variables to store created data across tests
    concept_id = None
    property_ids = None
    endpoint_id = None
    
    def setup_method(self):
        """Check if API is running before each test"""
        try:
            response = requests.get(f"{BASE_URL}/health")
            if response.status_code != 200:
                pytest.skip("API server is not responding")
        except requests.exceptions.ConnectionError:
            pytest.skip("API server is not running on localhost:8000")
    
    def test_api_health_and_info(self):
        """Test basic API endpoints"""
        # Health check
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        
        # Root endpoint
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200
        data = response.json()
        assert "NEXUS API" in data["message"]
    
    def test_complete_ontology_workflow(self):
        """Test the complete ontology management workflow"""
        
        # 1. Create data source
        data_source_data = {
            "name": "Test Warehouse",
            "type": "postgres",
            "conn_secret_ref": "postgresql://test:test@localhost/warehouse"
        }
        response = requests.post(f"{BASE_URL}/api/ontology/data-sources", json=data_source_data)
        assert response.status_code == 200
        data_source_id = response.json()["id"]
        
        # 2. Create concept
        concept_data = {
            "namespace": "test",
            "name": "customer",
            "display_name": "Customer",
            "description": "Customer entity"
        }
        response = requests.post(f"{BASE_URL}/api/ontology/concepts", json=concept_data)
        assert response.status_code == 200
        concept_id = response.json()["id"]
        
        # 3. Create properties
        properties = [
            {"name": "id", "display_name": "Customer ID", "data_type": "STRING", "is_identifier": True},
            {"name": "email", "display_name": "Email", "data_type": "STRING", "is_identifier": False},
            {"name": "name", "display_name": "Full Name", "data_type": "STRING", "is_identifier": False}
        ]
        
        property_ids = []
        for prop in properties:
            prop["concept_id"] = concept_id
            response = requests.post(f"{BASE_URL}/api/ontology/properties", json=prop)
            assert response.status_code == 200
            property_ids.append(response.json()["id"])
        
        # 4. Create concept query
        query_data = {
            "concept_id": concept_id,
            "data_source_id": data_source_id,
            "sql_text": "SELECT id, email, name FROM customers"
        }
        response = requests.post(f"{BASE_URL}/api/ontology/concept-queries", json=query_data)
        assert response.status_code == 200
        
        # 5. Verify we can retrieve everything
        response = requests.get(f"{BASE_URL}/api/ontology/concepts")
        assert response.status_code == 200
        concepts = response.json()
        assert len(concepts) >= 1
        assert any(c["name"] == "customer" for c in concepts)
        
        response = requests.get(f"{BASE_URL}/api/ontology/properties?concept_id={concept_id}")
        assert response.status_code == 200
        props = response.json()
        assert len(props) == 3
        
        # Store in class variables for other tests to use
        TestNexusAPI.concept_id = concept_id
        TestNexusAPI.property_ids = property_ids
    
    def test_complete_endpoint_workflow(self):
        """Test the complete endpoint management workflow"""
        
        # Use data from ontology workflow test (or create if not available)
        if TestNexusAPI.concept_id is None:
            self.test_complete_ontology_workflow()
        
        concept_id = TestNexusAPI.concept_id
        property_ids = TestNexusAPI.property_ids
        
        # 1. Create endpoint
        import uuid
        unique_route = f"/api/customers-{uuid.uuid4().hex[:8]}"  # Make route unique
        endpoint_data = {
            "name": "customers_api",
            "route": unique_route,
            "subject_concept_id": concept_id,
            "response_format": "JSON",
            "enabled": True,
            "limit_default": 100
        }
        response = requests.post(f"{BASE_URL}/api/endpoints/", json=endpoint_data)
        if response.status_code != 200:
            print(f"Endpoint creation failed: {response.text}")
        assert response.status_code == 200
        endpoint_id = response.json()["id"]
        
        # 2. Add properties to endpoint
        for prop_id in property_ids:
            prop_data = {
                "endpoint_id": endpoint_id,
                "concept_id": concept_id,
                "property_id": prop_id,
                "include": True
            }
            response = requests.post(f"{BASE_URL}/api/endpoints/properties", json=prop_data)
            assert response.status_code == 200
        
        # 3. Add filters with new enum operators
        filter_data = {
            "endpoint_id": endpoint_id,
            "property_id": property_ids[1],  # email property
            "op": "=",  # Using FilterOperator enum value
            "param_name": "email",
            "required": False
        }
        response = requests.post(f"{BASE_URL}/api/endpoints/filters", json=filter_data)
        if response.status_code != 200:
            print(f"Filter creation failed: {response.text}")
            print(f"Filter data: {filter_data}")
        assert response.status_code == 200
        
        # Test different filter operators
        operators_to_test = [">=", "IN", "LIKE"]
        for op in operators_to_test:
            filter_data = {
                "endpoint_id": endpoint_id,
                "property_id": property_ids[0],  # id property
                "op": op,
                "param_name": f"test_{op.replace(' ', '_').lower()}",
                "required": False
            }
            response = requests.post(f"{BASE_URL}/api/endpoints/filters", json=filter_data)
            assert response.status_code == 200, f"Failed to create filter with operator {op}"
        
        # 4. Add ordering
        order_data = {
            "endpoint_id": endpoint_id,
            "property_id": property_ids[2],  # name property
            "direction": "ASC",
            "priority": 0
        }
        response = requests.post(f"{BASE_URL}/api/endpoints/orders", json=order_data)
        assert response.status_code == 200
        
        # 5. Verify endpoint configuration
        response = requests.get(f"{BASE_URL}/api/endpoints/{endpoint_id}")
        assert response.status_code == 200
        endpoint = response.json()
        assert endpoint["name"] == "customers_api"
        assert endpoint["enabled"] is True
        
        # Store endpoint_id for other tests
        TestNexusAPI.endpoint_id = endpoint_id
    
    def test_query_compilation(self):
        """Test the query compiler functionality"""
        
        # Use endpoint from previous test (or create if not available)
        if TestNexusAPI.endpoint_id is None:
            self.test_complete_endpoint_workflow()
        
        endpoint_id = TestNexusAPI.endpoint_id
        
        # Test query compilation
        response = requests.get(f"{BASE_URL}/compile/{endpoint_id}?limit=10")
        assert response.status_code == 200
        
        compiled = response.json()
        assert "sql" in compiled
        assert "params" in compiled
        assert "LIMIT 10" in compiled["sql"]
        
        # Test with filters
        response = requests.get(f"{BASE_URL}/compile/{endpoint_id}?email=test@example.com")
        assert response.status_code == 200
        
        compiled = response.json()
        assert "WHERE" in compiled["sql"]
        assert "param_email" in compiled["params"]
    
    def test_filter_operator_validation(self):
        """Test that filter operators are properly validated"""
        
        # Use data from previous tests (or create if not available)
        if TestNexusAPI.concept_id is None:
            self.test_complete_ontology_workflow()
        
        concept_id = TestNexusAPI.concept_id
        property_ids = TestNexusAPI.property_ids
        
        import uuid
        endpoint_data = {
            "name": "test_filters",
            "route": f"/api/test-filters-{uuid.uuid4().hex[:8]}",  # Make route unique
            "subject_concept_id": concept_id
        }
        response = requests.post(f"{BASE_URL}/api/endpoints/", json=endpoint_data)
        assert response.status_code == 200
        endpoint_id = response.json()["id"]
        
        # Test valid operators
        valid_ops = ["=", "!=", ">", ">=", "<", "<=", "IN", "LIKE", "IS NULL"]
        for op in valid_ops:
            filter_data = {
                "endpoint_id": endpoint_id,
                "property_id": property_ids[0],
                "op": op,
                "param_name": f"test_{op.replace(' ', '_').replace('=', 'eq').replace('>', 'gt').replace('<', 'lt').replace('!', 'not').lower()}",
                "required": False
            }
            response = requests.post(f"{BASE_URL}/api/endpoints/filters", json=filter_data)
            assert response.status_code == 200, f"Valid operator {op} was rejected"
        
        # Test invalid operator
        invalid_filter_data = {
            "endpoint_id": endpoint_id,
            "property_id": property_ids[0],
            "op": "INVALID_OPERATOR",
            "param_name": "test_invalid",
            "required": False
        }
        response = requests.post(f"{BASE_URL}/api/endpoints/filters", json=invalid_filter_data)
        assert response.status_code == 422  # Validation error
    
    def test_crud_operations(self):
        """Test basic CRUD operations across all entities"""
        
        # Create
        concept_data = {"namespace": "crud", "name": "test_entity", "display_name": "Test Entity"}
        response = requests.post(f"{BASE_URL}/api/ontology/concepts", json=concept_data)
        assert response.status_code == 200
        concept_id = response.json()["id"]
        
        # Read
        response = requests.get(f"{BASE_URL}/api/ontology/concepts/{concept_id}")
        assert response.status_code == 200
        concept = response.json()
        assert concept["name"] == "test_entity"
        
        # Update
        updated_data = {"namespace": "crud", "name": "test_entity", "display_name": "Updated Entity"}
        response = requests.put(f"{BASE_URL}/api/ontology/concepts/{concept_id}", json=updated_data)
        assert response.status_code == 200
        assert response.json()["display_name"] == "Updated Entity"
        
        # Delete
        response = requests.delete(f"{BASE_URL}/api/ontology/concepts/{concept_id}")
        assert response.status_code == 200
        
        # Verify deleted
        response = requests.get(f"{BASE_URL}/api/ontology/concepts/{concept_id}")
        assert response.status_code == 404
    
    def test_api_documentation(self):
        """Test that API documentation is accessible"""
        
        # Test OpenAPI JSON
        response = requests.get(f"{BASE_URL}/openapi.json")
        assert response.status_code == 200
        openapi_spec = response.json()
        assert "openapi" in openapi_spec
        assert openapi_spec["info"]["title"] == "NEXUS"
        
        # Test Swagger UI
        response = requests.get(f"{BASE_URL}/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
    
    def test_error_handling(self):
        """Test proper error handling"""
        
        # Test 404 for non-existent resources
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = requests.get(f"{BASE_URL}/api/ontology/concepts/{fake_id}")
        assert response.status_code == 404
        
        # Test validation errors
        invalid_concept = {"namespace": "test"}  # Missing required fields
        response = requests.post(f"{BASE_URL}/api/ontology/concepts", json=invalid_concept)
        assert response.status_code == 422
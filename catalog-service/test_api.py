"""
Simple test script to verify the API endpoints
"""
import asyncio
import sys
from uuid import uuid4

sys.path.insert(0, '.')

from app.main import app
from app.database import init_db
from fastapi.testclient import TestClient


async def setup_db():
    await init_db()

asyncio.run(setup_db())

client = TestClient(app)


def test_health():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    print("Health check passed")


def test_create_product():
    """Test creating a product"""
    product_data = {
        "name": "Test Laptop",
        "description": "A powerful laptop for testing",
        "price": 75000.00,
        "stock": 10,
        "category": "Electronics",
        "status": "ACTIVE"
    }
    
    response = client.post("/products", json=product_data)
    if response.status_code != 201:
        print(f"Create failed: {response.status_code} - {response.text}")
    assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"
    data = response.json()
    assert data["name"] == product_data["name"]
    assert float(data["price"]) == product_data["price"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data
    print(f"Product created with ID: {data['id']}")
    return data["id"]


def test_get_product(product_id):
    """Test getting a product by ID"""
    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id
    print(f"Product retrieved: {data['name']}")


def test_list_products():
    """Test listing products with pagination"""
    response = client.get("/products?page=0&size=10")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "totalElements" in data
    assert "page" in data
    assert "size" in data
    print(f"Products listed: {data['totalElements']} total, {len(data['items'])} on page")


def test_list_products_with_filters():
    """Test listing products with filters"""
    response = client.get("/products?status=ACTIVE&category=Electronics")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    for item in data["items"]:
        assert item["status"] == "ACTIVE"
        assert item["category"] == "Electronics"
    print(f"Filtered products: {len(data['items'])} items")


def test_update_product(product_id):
    """Test updating a product"""
    update_data = {
        "name": "Updated Laptop Pro",
        "description": "Updated description",
        "price": 85000.00,
        "stock": 5,
        "category": "Electronics",
        "status": "ACTIVE"
    }
    
    response = client.put(f"/products/{product_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == update_data["name"]
    assert float(data["price"]) == update_data["price"]
    print(f"Product updated: {data['name']}")


def test_delete_product(product_id):
    """Test soft deleting a product"""
    response = client.delete(f"/products/{product_id}")
    assert response.status_code == 204
    
    # Verify it's archived
    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ARCHIVED"
    print(f"Product archived (soft deleted)")


def test_get_nonexistent_product():
    """Test getting a non-existent product"""
    fake_id = str(uuid4())
    response = client.get(f"/products/{fake_id}")
    assert response.status_code == 404
    print("404 error for non-existent product")


def run_tests():
    """Run all tests"""
    print("\n=== Running API Tests ===\n")
    
    try:
        test_health()
        product_id = test_create_product()
        test_get_product(product_id)
        test_list_products()
        test_list_products_with_filters()
        test_update_product(product_id)
        test_delete_product(product_id)
        test_get_nonexistent_product()
        
        print("\n=== All tests passed! ===\n")
        return True
    except AssertionError as e:
        print(f"\nTest failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\nError: {e}\n")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
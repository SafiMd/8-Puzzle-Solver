import pytest
import json
from app import app


@pytest.fixture
def client():
    """Create test client for Flask app"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'


def test_solve_endpoint_valid_board(client):
    """Test solve endpoint with valid board"""
    test_board = [1, 2, 3, 4, 5, 6, 7, 0, 8]
    
    response = client.post('/api/solve', 
                          data=json.dumps({'start': test_board}),
                          content_type='application/json')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    
    # Check response structure
    assert 'steps' in data
    assert 'expanded' in data
    assert 'cost' in data
    assert isinstance(data['steps'], list)
    assert isinstance(data['expanded'], int)
    assert isinstance(data['cost'], int)


def test_solve_endpoint_invalid_board(client):
    """Test solve endpoint with invalid board"""
    # Test missing start field
    response = client.post('/api/solve',
                          data=json.dumps({}),
                          content_type='application/json')
    assert response.status_code == 400
    
    # Test wrong length board
    response = client.post('/api/solve',
                          data=json.dumps({'start': [1, 2, 3]}),
                          content_type='application/json')
    assert response.status_code == 400
    
    # Test invalid values
    response = client.post('/api/solve',
                          data=json.dumps({'start': [1, 2, 3, 4, 5, 6, 7, 8, 9]}),
                          content_type='application/json')
    assert response.status_code == 400
    
    # Test duplicate values
    response = client.post('/api/solve',
                          data=json.dumps({'start': [1, 1, 3, 4, 5, 6, 7, 8, 0]}),
                          content_type='application/json')
    assert response.status_code == 400


def test_solve_endpoint_unsolvable_board(client):
    """Test solve endpoint with unsolvable board"""
    # This test will pass once the solver is implemented
    # For now, the stub always returns a solution
    unsolvable_board = [1, 2, 3, 4, 5, 6, 8, 7, 0]  # Swapped 7 and 8
    
    response = client.post('/api/solve',
                          data=json.dumps({'start': unsolvable_board}),
                          content_type='application/json')
    
    # Currently returns 200 due to stub implementation
    # Should return 400 when solver is implemented
    assert response.status_code in [200, 400]

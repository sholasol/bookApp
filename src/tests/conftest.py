from unittest.mock import Mock
import pytest
import uuid
from fastapi.testclient import TestClient
from src import app
from src.db.main import get_session
from src.auth.dependencies import get_current_user
# ✅ Import the actual instances used in Depends()
import src.books.routes as book_routes
import src.auth.routes as auth_routes

mock_session = Mock()
mock_user_service = Mock()
mock_book_service = Mock()

# Override session
app.dependency_overrides[get_session] = lambda: mock_session

# Override current user
mock_user = Mock()
mock_user.is_verified = True
mock_user.role = "admin"
app.dependency_overrides[get_current_user] = lambda: mock_user

# ✅ Override the instances, not the classes
app.dependency_overrides[book_routes.access_token_bearer] = lambda: {
    "user": {"email": "test@test.com", "id": str(uuid.uuid4())},
    "refresh": False
}
app.dependency_overrides[book_routes.role_checker] = lambda: mock_user


@pytest.fixture
def fake_session():
    return mock_session

@pytest.fixture
def fake_user_service():
    return mock_user_service

@pytest.fixture
def fake_book_service():
    mock_book_service.reset_mock()
    return mock_book_service

@pytest.fixture
def test_client():
    return TestClient(app, base_url="http://testserver")







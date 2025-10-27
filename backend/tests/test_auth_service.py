import pytest
from app.services.auth_service import AuthService
from app.models.user import User
from app.schemas.auth import UserCreate
from app.core.security import verify_password


def test_register_user(db_session):
    """Test user registration."""
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="newuser@example.com",
        password="SecurePass123!",
        full_name="Test User"
    )
    
    user = auth_service.register(user_data)
    
    assert user.email == "newuser@example.com"
    assert user.full_name == "Test User"
    assert user.hashed_password is not None
    assert user.hashed_password != "SecurePass123!"
    assert verify_password("SecurePass123!", user.hashed_password)


def test_register_duplicate_email(db_session):
    """Test that registering with duplicate email fails."""
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="duplicate@example.com",
        password="SecurePass123!",
        full_name="User One"
    )
    
    auth_service.register(user_data)
    
    with pytest.raises(Exception):
        auth_service.register(user_data)


def test_authenticate_user(db_session):
    """Test user authentication."""
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="authuser@example.com",
        password="MyPassword123!",
        full_name="Auth User"
    )
    
    created_user = auth_service.register(user_data)
    
    authenticated_user = auth_service.authenticate(
        email="authuser@example.com",
        password="MyPassword123!"
    )
    
    assert authenticated_user is not None
    assert authenticated_user.id == created_user.id
    assert authenticated_user.email == "authuser@example.com"


def test_authenticate_wrong_password(db_session):
    """Test authentication with wrong password."""
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="wrongpass@example.com",
        password="CorrectPass123!",
        full_name="Wrong Pass User"
    )
    
    auth_service.register(user_data)
    
    authenticated_user = auth_service.authenticate(
        email="wrongpass@example.com",
        password="WrongPassword123!"
    )
    
    assert authenticated_user is None


def test_authenticate_nonexistent_user(db_session):
    """Test authentication with non-existent user."""
    auth_service = AuthService(db_session)
    
    authenticated_user = auth_service.authenticate(
        email="nonexistent@example.com",
        password="AnyPassword123!"
    )
    
    assert authenticated_user is None


def test_get_user_by_id(db_session):
    """Test retrieving user by ID."""
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="getuser@example.com",
        password="Password123!",
        full_name="Get User"
    )
    
    created_user = auth_service.register(user_data)
    
    retrieved_user = auth_service.get_user_by_id(created_user.id)
    
    assert retrieved_user is not None
    assert retrieved_user.id == created_user.id
    assert retrieved_user.email == "getuser@example.com"


def test_get_user_by_email(db_session):
    """Test retrieving user by email."""
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="getuserbyemail@example.com",
        password="Password123!",
        full_name="Get By Email User"
    )
    
    auth_service.register(user_data)
    
    retrieved_user = auth_service.get_user_by_email("getuserbyemail@example.com")
    
    assert retrieved_user is not None
    assert retrieved_user.email == "getuserbyemail@example.com"

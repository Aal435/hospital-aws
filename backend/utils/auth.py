from flask_jwt_extended import create_access_token
from datetime import timedelta

def generate_tokens(user_id, email):
    """
    Generate JWT access token
    
    Args:
        user_id: User ID
        email: User email
    
    Returns:
        str: JWT access token
    """
    access_token = create_access_token(
        identity=str(user_id),
        expires_delta=timedelta(days=30),
        additional_claims={'email': email}
    )
    return access_token

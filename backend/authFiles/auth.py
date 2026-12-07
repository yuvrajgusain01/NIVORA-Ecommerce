
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from ecommerce_02.backend.database.dbConfig import get_db
from ecommerce_02.backend.database.databaseModel import User
from ecommerce_02.backend.authFiles.supabaseClient import get_supabase_client


http_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(http_bearer),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise credentials_exception

    token = credentials.credentials

    try:
        # Verify the access token with Supabase Auth
        supabase = get_supabase_client()
        response = supabase.auth.get_user(token)

        if not response or not response.user:
            raise credentials_exception

        # Get Supabase user's UUID
        supabase_uid = str(response.user.id)

    except HTTPException:
        raise

    except Exception:
        raise credentials_exception

    # Find the corresponding user in our PostgreSQL database
    current_user = (
        db.query(User)
        .filter(User.supabase_uid == supabase_uid)
        .first()
    )

    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is not linked to the application"
        )

    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been deactivated"
        )

    return current_user


def get_current_admin(
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )

    return current_user

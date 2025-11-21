from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token
from app.core.password import get_password_hash, verify_password
from app.crud.user_crud import UserCRUD
from app.schemas.auth import Token, UserRegister
from app.schemas.user import UserResponse, UserCreate 

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Inscription publique - Création de compte utilisateur"""
    user_crud = UserCRUD(db)
    
 
    if user_crud.get_user_by_email(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un utilisateur avec cet email existe déjà"
        )
    
   
    user_create_data = UserCreate(
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name,
        role="user",  
        is_active=True
    )
    
    return user_crud.create_user(user_create_data)

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Connexion - Génère un token JWT"""
    user_crud = UserCRUD(db)
    user = user_crud.get_user_by_email(form_data.username) 
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Compte utilisateur désactivé"
        )
    
   
    access_token = create_access_token(
        data={
            "sub": user.email,
            "user_id": user.id,
            "role": user.role
        }
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
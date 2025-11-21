from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.security import get_current_admin_user
from app.core.database import get_db
from app.crud.user_crud import UserCRUD
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse

router = APIRouter(prefix="/admin/users", tags=["users"])

@router.get("/", response_model=UserListResponse)
def get_users(
    page: int = Query(1, ge=1, description="Numéro de page"),
    page_size: int = Query(20, ge=1, le=100, description="Taille de la page"),
    search: Optional[str] = Query(None, description="Recherche par email ou nom"),
    role: Optional[str] = Query(None, description="Filtrer par rôle"),
    is_active: Optional[bool] = Query(None, description="Filtrer par statut actif"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin_user) 
):
    """Liste paginée des utilisateurs (Admin seulement)"""
    crud = UserCRUD(db)
    
    skip = (page - 1) * page_size
    
    users = crud.get_users(
        skip=skip,
        limit=page_size,
        search=search,
        role=role,
        is_active=is_active
    )
    
    total = crud.get_users_count(search=search, role=role, is_active=is_active)
    total_pages = (total + page_size - 1) // page_size
    
    return UserListResponse(
        users=users,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int,
            db: Session = Depends(get_db),
            current_user = Depends(get_current_admin_user)):
    """Récupère un utilisateur par son ID (Admin seulement)"""
    crud = UserCRUD(db)
    user = crud.get_user(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )
    
    return user

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate,
                db: Session = Depends(get_db),
                current_user = Depends(get_current_admin_user) ):
    """Crée un nouvel utilisateur (Admin seulement)"""
    crud = UserCRUD(db)
    
    try:
        return crud.create_user(user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int,
                user_update: UserUpdate,
                db: Session = Depends(get_db),
                current_user = Depends(get_current_admin_user) ):
    """Met à jour un utilisateur (Admin seulement)"""
    crud = UserCRUD(db)
    
    try:
        user = crud.update_user(user_id, user_update)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé"
            )
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int,
                db: Session = Depends(get_db),
                current_user = Depends(get_current_admin_user) ):
    """Supprime un utilisateur (Admin seulement)"""
    crud = UserCRUD(db)
    
    if not crud.delete_user(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )

@router.patch("/{user_id}/toggle-active", response_model=UserResponse)
def toggle_user_active(user_id: int,
                       db: Session = Depends(get_db),
                       current_user = Depends(get_current_admin_user) ):
    """Active/désactive un utilisateur (Admin seulement)"""
    crud = UserCRUD(db)
    
    user = crud.toggle_user_active(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )
    
    return user

@router.patch("/{user_id}/change-role", response_model=UserResponse)
def change_user_role(user_id: int, 
                     new_role: str, 
                     db: Session = Depends(get_db),
                     current_user = Depends(get_current_admin_user) ):
    """Change le rôle d'un utilisateur (Admin seulement)"""
    crud = UserCRUD(db)
    
    try:
        user = crud.change_user_role(user_id, new_role)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Utilisateur non trouvé"
            )
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
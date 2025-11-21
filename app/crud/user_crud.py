from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import Optional, List

from app.models.models import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.password import get_password_hash, verify_password

class UserCRUD:
    def __init__(self, db: Session):
        self.db = db

    def get_user(self, user_id: int) -> Optional[User]:
        """Récupère un utilisateur par son ID"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Récupère un utilisateur par son email"""
        return self.db.query(User).filter(User.email == email).first()

    def get_users(
        self, 
        skip: int = 0, 
        limit: int = 100,
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[User]:
        """Récupère une liste paginée d'utilisateurs avec filtres"""
        query = self.db.query(User)
        
    
        if search:
            query = query.filter(
                or_(
                    User.email.ilike(f"%{search}%"),
                    User.full_name.ilike(f"%{search}%")
                )
            )
  
        if role:
            query = query.filter(User.role == role)
        
  
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        return query.offset(skip).limit(limit).all()

    def get_users_count(
        self,
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> int:
        """Compte le nombre total d'utilisateurs avec filtres"""
        query = self.db.query(func.count(User.id))
        
        if search:
            query = query.filter(
                or_(
                    User.email.ilike(f"%{search}%"),
                    User.full_name.ilike(f"%{search}%")
                )
            )
        
        if role:
            query = query.filter(User.role == role)
        
        if is_active is not None:
            query = query.filter(User.is_active == is_active)
        
        return query.scalar()

    def create_user(self, user: UserCreate) -> User:
        """Crée un nouvel utilisateur"""
       
        if self.get_user_by_email(user.email):
            raise ValueError("Un utilisateur avec cet email existe déjà")
        
        
        hashed_password = get_password_hash(user.password)
        
        db_user = User(
            email=user.email,
            hashed_password=hashed_password,
            full_name=user.full_name,
            is_active=user.is_active,
            role=user.role
        )
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def update_user(self, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Met à jour un utilisateur"""
        db_user = self.get_user(user_id)
        if not db_user:
            return None
        
        update_data = user_update.dict(exclude_unset=True)
        
        
        if 'password' in update_data:
            
            update_data['hashed_password'] = get_password_hash(update_data.pop('password'))
        
       
        if 'email' in update_data and update_data['email'] != db_user.email:
            if self.get_user_by_email(update_data['email']):
                raise ValueError("Un utilisateur avec cet email existe déjà")
        
        for field, value in update_data.items():
            setattr(db_user, field, value)
        
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def delete_user(self, user_id: int) -> bool:
        """Supprime un utilisateur"""
        db_user = self.get_user(user_id)
        if not db_user:
            return False
        
        self.db.delete(db_user)
        self.db.commit()
        return True

    def toggle_user_active(self, user_id: int) -> Optional[User]:
        """Active/désactive un utilisateur"""
        db_user = self.get_user(user_id)
        if not db_user:
            return None
        
        db_user.is_active = not db_user.is_active
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def change_user_role(self, user_id: int, new_role: str) -> Optional[User]:
        """Change le rôle d'un utilisateur"""
        if new_role not in ['user', 'admin']:
            raise ValueError("Le rôle doit être 'user' ou 'admin'")
        
        db_user = self.get_user(user_id)
        if not db_user:
            return None
        
        db_user.role = new_role
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authentifie un utilisateur par email et mot de passe"""
        user = self.get_user_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
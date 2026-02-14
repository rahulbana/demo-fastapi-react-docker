"""
Role Management Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Role
from app.schemas import (
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    MessageResponse,
)
from app.dependencies import get_current_admin_user
from app.models import User

router = APIRouter(prefix="/roles", tags=["roles"])


@router.get("", response_model=List[RoleResponse])
async def list_roles(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> List[Role]:
    """
    List all roles (Admin only)
    
    Args:
        skip: Number of roles to skip
        limit: Maximum number of roles to return
        current_user: Current authenticated admin user
        db: Database session
    
    Returns:
        List of roles
    """
    roles = db.query(Role).filter(Role.is_active == True).offset(skip).limit(limit).all()
    return roles


@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(
    role_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> Role:
    """
    Get role by ID (Admin only)
    
    Args:
        role_id: Role ID
        current_user: Current authenticated admin user
        db: Database session
    
    Returns:
        Role data
    
    Raises:
        HTTPException: If role not found
    """
    role = db.query(Role).filter(Role.id == role_id).first()
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )
    
    return role


@router.post("", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    role_data: RoleCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> Role:
    """
    Create a new role (Admin only)
    
    Args:
        role_data: Role data
        current_user: Current authenticated admin user
        db: Database session
    
    Returns:
        Created role
    
    Raises:
        HTTPException: If role name already exists
    """
    # Check if role already exists
    existing_role = db.query(Role).filter(Role.name == role_data.name).first()
    if existing_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role already exists",
        )
    
    new_role = Role(
        name=role_data.name,
        description=role_data.description,
        is_active=role_data.is_active,
    )
    
    db.add(new_role)
    db.commit()
    db.refresh(new_role)
    
    return new_role


@router.patch("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: int,
    role_update: RoleUpdate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> Role:
    """
    Update role (Admin only)
    
    Args:
        role_id: Role ID
        role_update: Updated role data
        current_user: Current authenticated admin user
        db: Database session
    
    Returns:
        Updated role
    
    Raises:
        HTTPException: If role not found or name already exists
    """
    role = db.query(Role).filter(Role.id == role_id).first()
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )
    
    # Prevent updating built-in roles
    if role.name in ["admin", "user", "moderator"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot modify built-in roles",
        )
    
    # Check if new name is unique
    if role_update.name and role_update.name != role.name:
        existing_role = db.query(Role).filter(Role.name == role_update.name).first()
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role name already exists",
            )
        role.name = role_update.name
    
    # Update other fields
    if role_update.description is not None:
        role.description = role_update.description
    
    if role_update.is_active is not None:
        role.is_active = role_update.is_active
    
    db.commit()
    db.refresh(role)
    
    return role


@router.delete("/{role_id}", response_model=MessageResponse)
async def delete_role(
    role_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
) -> dict:
    """
    Delete role (Admin only)
    
    Args:
        role_id: Role ID
        current_user: Current authenticated admin user
        db: Database session
    
    Returns:
        Success message
    
    Raises:
        HTTPException: If role not found or is a built-in role
    """
    role = db.query(Role).filter(Role.id == role_id).first()
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )
    
    # Prevent deleting built-in roles
    if role.name in ["admin", "user", "moderator"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete built-in roles",
        )
    
    db.delete(role)
    db.commit()
    
    return {"message": "Role deleted successfully"}

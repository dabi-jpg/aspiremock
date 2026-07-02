from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.models.domain import User, Role, Department, AuditLog
from backend.schemas.domain import User as UserSchema, UserCreate, UserCreateResponse, UserUpdate
from backend.routers.auth import get_current_user
from backend.security.auth import get_password_hash
import secrets
import string
from typing import List

router = APIRouter(prefix="/users", tags=["users"])

def check_admin(current_user: User):
    if not current_user.role or current_user.role.role_name != "IT Administrator":
        raise HTTPException(status_code=403, detail="Not enough permissions")

def generate_temp_password():
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(chars) for _ in range(10))

def log_action(db: Session, performed_by: int, action: str, entity_id: int = None):
    db_log = AuditLog(performed_by=performed_by, action=action, entity="User", entity_id=entity_id)
    db.add(db_log)
    db.commit()

@router.post("/", response_model=UserCreateResponse)
def create_user(user: UserCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    check_admin(current_user)
    
    max_emp = db.query(User.employee_id).order_by(User.employee_id.desc()).first()
    if max_emp and max_emp[0].startswith("EMP"):
        try:
            num = int(max_emp[0][3:])
            next_num = num + 1
        except ValueError:
            next_num = db.query(User).count() + 1
    else:
        next_num = 1
    emp_id = f"EMP{next_num:06d}"
    
    temp_password = generate_temp_password()
    hashed_pw = get_password_hash(temp_password)
    
    db_user = User(
        employee_id=emp_id,
        full_name=user.full_name,
        password_hash=hashed_pw,
        role_id=user.role_id,
        department_id=user.department_id,
        status="Active",
        is_active=True,
        must_change_password=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    log_action(db, current_user.id, f"Created User {emp_id}", db_user.id)
    
    res_dict = db_user.__dict__.copy()
    res_dict["temp_password"] = temp_password
    res_dict["employee_id"] = emp_id
    return res_dict

@router.get("/me", response_model=UserSchema)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/", response_model=List[UserSchema])
def get_all_users(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Anyone authenticated can view users (e.g. Employee Directory or direct chat)
    return db.query(User).all()

@router.put("/{user_id}", response_model=UserSchema)
def update_user(user_id: int, user_update: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # IT Admin can edit anyone's details. HR can edit details. Users can edit their own phone/profile_picture.
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    is_hr = current_user.role and current_user.role.role_name == "HR"
    is_self = current_user.id == user_id
    
    if not (is_admin or is_hr or is_self):
        raise HTTPException(status_code=403, detail="Not authorized to edit this profile")

    # Admins/HR only fields
    if user_update.role_id is not None or user_update.department_id is not None or user_update.is_active is not None or user_update.status is not None:
        if not (is_admin or is_hr):
            raise HTTPException(status_code=403, detail="Only Admins or HR can edit administrative settings")
        
        # Admin only role changes
        if user_update.role_id is not None and not is_admin:
            raise HTTPException(status_code=403, detail="Only IT Administrators can assign roles")
            
        if user_update.role_id is not None:
            db_user.role_id = user_update.role_id
            log_action(db, current_user.id, "Role Changed", db_user.id)
        if user_update.department_id is not None:
            db_user.department_id = user_update.department_id
            log_action(db, current_user.id, "Department Changed", db_user.id)
        if user_update.is_active is not None:
            db_user.is_active = user_update.is_active
        if user_update.status is not None:
            db_user.status = user_update.status

    # Other editable fields
    if user_update.full_name is not None:
        if not (is_admin or is_hr or is_self):
            raise HTTPException(status_code=403, detail="Unauthorized")
        db_user.full_name = user_update.full_name

    if user_update.phone is not None:
        db_user.phone = user_update.phone
        
    if user_update.designation is not None:
        if not (is_admin or is_hr):
            raise HTTPException(status_code=403, detail="Unauthorized")
        db_user.designation = user_update.designation
        
    if user_update.profile_picture is not None:
        db_user.profile_picture = user_update.profile_picture
        
    db.commit()
    db.refresh(db_user)
    log_action(db, current_user.id, "Profile Updated", db_user.id)
    return db_user

@router.delete("/{user_id}")
def delete_user(user_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    check_admin(current_user)
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    emp_id = db_user.employee_id
    db.delete(db_user)
    db.commit()
    
    log_action(db, current_user.id, f"Deleted User {emp_id}", user_id)
    return {"msg": f"User {emp_id} deleted successfully"}

@router.post("/{user_id}/reset-password")
def reset_password(user_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    check_admin(current_user)
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    temp_password = generate_temp_password()
    db_user.password_hash = get_password_hash(temp_password)
    db_user.must_change_password = True
    db.commit()
    
    log_action(db, current_user.id, "Password Reset", db_user.id)
    return {"temp_password": temp_password, "msg": "Password reset successfully"}

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.models.domain import User, Assignment
from backend.schemas.domain import AssignmentCreate, AssignmentResponse, AssignmentUpdate
from backend.routers.auth import get_current_user
from typing import List, Optional

router = APIRouter(prefix="/assignments", tags=["assignments"])

@router.post("/", response_model=AssignmentResponse)
def create_assignment(assignment: AssignmentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    is_pm = current_user.role and current_user.role.role_name == "Project Manager"
    is_mgr = current_user.role and current_user.role.role_name == "Manager"
    
    if not (is_admin or is_pm or is_mgr):
        raise HTTPException(status_code=403, detail="Not enough permissions to assign tasks")

    db_ass = Assignment(
        title=assignment.title,
        description=assignment.description,
        priority=assignment.priority,
        deadline=assignment.deadline,
        status="Pending",
        assigned_to=assignment.assigned_to,
        project_id=assignment.project_id,
        assigned_by=current_user.id
    )
    db.add(db_ass)
    db.commit()
    db.refresh(db_ass)
    return db_ass

@router.get("/", response_model=List[AssignmentResponse])
def get_assignments(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    
    if is_admin:
        return db.query(Assignment).all()
        
    # Return tasks assigned to the user or assigned by the user
    return db.query(Assignment).filter(
        (Assignment.assigned_to == current_user.id) | (Assignment.assigned_by == current_user.id)
    ).all()

@router.get("/{assignment_id}", response_model=AssignmentResponse)
def get_assignment_by_id(assignment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
        
    # Check permissions (must be assignee, assigner, or admin)
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    if not (is_admin or assignment.assigned_to == current_user.id or assignment.assigned_by == current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized to view this assignment")
        
    return assignment

@router.put("/{assignment_id}", response_model=AssignmentResponse)
def update_assignment_status(assignment_id: int, update: AssignmentUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
        
    # Anyone who is the assignee, assigner, or admin can update status
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    is_assignee = assignment.assigned_to == current_user.id
    is_assigner = assignment.assigned_by == current_user.id
    
    if not (is_admin or is_assignee or is_assigner):
        raise HTTPException(status_code=403, detail="Not authorized to update this assignment")
        
    assignment.status = update.status
    db.commit()
    db.refresh(assignment)
    return assignment

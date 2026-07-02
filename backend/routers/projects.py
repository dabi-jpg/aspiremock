from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.models.domain import User, Project, ProjectMember, TeamMember, Team
from backend.schemas.domain import ProjectCreate, ProjectResponse, ProjectMemberAdd, User as UserSchema
from backend.routers.auth import get_current_user
from typing import List, Optional

router = APIRouter(prefix="/projects", tags=["projects"])

@router.post("/", response_model=ProjectResponse)
def create_project(project: ProjectCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    is_pm = current_user.role and current_user.role.role_name == "Project Manager"
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    
    if not (is_pm or is_admin):
        raise HTTPException(status_code=403, detail="Only PMs and Admins can create projects")

    db_project = Project(
        project_name=project.project_name,
        description=project.description,
        deadline=project.deadline,
        priority=project.priority,
        status=project.status,
        project_manager=current_user.id,
        department_id=project.department_id
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    
    # Add PM to ProjectMember list automatically
    pm_member = ProjectMember(project_id=db_project.id, user_id=current_user.id)
    db.add(pm_member)
    db.commit()

    return db_project

@router.get("/", response_model=List[ProjectResponse])
def get_projects(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    if is_admin:
        return db.query(Project).all()
        
    # Return projects where user is project member or project manager or in same department
    from sqlalchemy import text
    proj_ids = [r[0] for r in db.execute(
        text("SELECT project_id FROM project_members WHERE user_id = :uid"), {"uid": current_user.id}
    ).fetchall()]
    
    projects = db.query(Project).filter(
        (Project.id.in_(proj_ids)) | 
        (Project.project_manager == current_user.id) | 
        (Project.department_id == current_user.department_id)
    ).all()
    
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
def get_project_by_id(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return proj

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(project_id: int, project_update: ProjectCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    # Verify PM or Admin
    is_mgr = proj.project_manager == current_user.id
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    if not (is_mgr or is_admin):
        raise HTTPException(status_code=403, detail="Not authorized to edit project")
        
    proj.project_name = project_update.project_name
    proj.description = project_update.description
    proj.deadline = project_update.deadline
    proj.priority = project_update.priority
    proj.status = project_update.status
    if project_update.department_id is not None:
        proj.department_id = project_update.department_id
        
    db.commit()
    db.refresh(proj)
    return proj

@router.delete("/{project_id}")
def delete_project(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    is_mgr = proj.project_manager == current_user.id
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    if not (is_mgr or is_admin):
        raise HTTPException(status_code=403, detail="Not authorized to delete project")
        
    db.delete(proj)
    db.commit()
    return {"msg": "Project deleted successfully"}

@router.post("/{project_id}/members")
def add_project_member(project_id: int, member: ProjectMemberAdd, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    is_mgr = proj.project_manager == current_user.id
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    if not (is_mgr or is_admin):
        raise HTTPException(status_code=403, detail="Not authorized to manage project members")
        
    already_member = db.query(ProjectMember).filter(ProjectMember.project_id == project_id, ProjectMember.user_id == member.user_id).first()
    if not already_member:
        db_member = ProjectMember(project_id=project_id, user_id=member.user_id)
        db.add(db_member)
        db.commit()
    return {"msg": "Member added to project successfully"}

@router.get("/{project_id}/members", response_model=List[UserSchema])
def get_project_members(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Join ProjectMember and User
    members = db.query(User).join(ProjectMember, User.id == ProjectMember.user_id).filter(ProjectMember.project_id == project_id).all()
    return members

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database.session import get_db
from backend.models.domain import (
    Department, Team, TeamMember, LeaveRequest, Attendance,
    File, Announcement, AuditLog, LoginHistory, CompanySetting, User, Role
)
from backend.schemas.domain import (
    Department as DeptSchema, TeamResponse, TeamCreate,
    LeaveRequestCreate, LeaveRequestResponse, AttendanceResponse,
    FileResponse, AnnouncementCreate, AnnouncementResponse,
    AuditLogResponse, CompanySettingCreate, CompanySettingResponse,
    User as UserSchema
)
from backend.routers.auth import get_current_user
from typing import List, Optional
import datetime
from sqlalchemy import text, func

router = APIRouter(prefix="/features", tags=["features"])

# Helper for Audit Logs
def log_action(db: Session, performed_by: int, action: str, entity: str = None, entity_id: int = None, details: str = None):
    db_log = AuditLog(performed_by=performed_by, action=action, entity=entity, entity_id=entity_id, details=details)
    db.add(db_log)
    db.commit()

# --- DASHBOARD STATS ---
@router.get("/dashboard-stats")
def get_dashboard_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from backend.models.domain import Assignment, Project, ChatMember, Chat, Announcement
    
    # Assignments count
    ass_count = db.query(func.count(Assignment.id)).filter(
        (Assignment.assigned_to == current_user.id) | (Assignment.assigned_by == current_user.id)
    ).scalar()
    
    # Projects count
    proj_ids = [r[0] for r in db.execute(
        text("SELECT project_id FROM project_members WHERE user_id = :uid"), {"uid": current_user.id}
    ).fetchall()]
    proj_count = db.query(func.count(Project.id)).filter(
        (Project.id.in_(proj_ids)) | 
        (Project.project_manager == current_user.id) | 
        (Project.department_id == current_user.department_id)
    ).scalar()
    
    # Chat rooms count
    chat_count = db.query(func.count(ChatMember.id)).filter(ChatMember.user_id == current_user.id).scalar()
    
    # Announcements count
    ann_count = db.query(func.count(Announcement.id)).scalar()
    
    return {
        "assignments_count": ass_count,
        "projects_count": proj_count,
        "chats_count": chat_count,
        "announcements_count": ann_count
    }

# --- DEPARTMENTS ---
@router.get("/departments", response_model=List[DeptSchema])
def get_departments(db: Session = Depends(get_db)):
    return db.query(Department).all()

@router.post("/departments", response_model=DeptSchema)
def create_department(dept: DeptSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.role or current_user.role.role_name != "IT Administrator":
        raise HTTPException(status_code=403, detail="Only IT Admins can create departments")
    db_dept = Department(department_name=dept.department_name, description=dept.description)
    db.add(db_dept)
    db.commit()
    db.refresh(db_dept)
    log_action(db, current_user.id, f"Created Department {dept.department_name}", "Department", db_dept.id)
    return db_dept

# --- TEAMS ---
@router.get("/teams", response_model=List[TeamResponse])
def get_teams(db: Session = Depends(get_db)):
    return db.query(Team).all()

@router.post("/teams", response_model=TeamResponse)
def create_team(team: TeamCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.role or current_user.role.role_name not in ["IT Administrator", "Manager"]:
        raise HTTPException(status_code=403, detail="Only IT Admins or Managers can create teams")
    db_team = Team(
        team_name=team.team_name,
        department_id=team.department_id,
        team_lead=team.team_lead,
        description=team.description
    )
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    log_action(db, current_user.id, f"Created Team {team.team_name}", "Team", db_team.id)
    return db_team

@router.post("/teams/{team_id}/members")
def add_team_member(team_id: int, user_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.role or current_user.role.role_name not in ["IT Administrator", "Manager"]:
        raise HTTPException(status_code=403, detail="Only IT Admins or Managers can assign team members")
    
    already_member = db.query(TeamMember).filter(TeamMember.team_id == team_id, TeamMember.user_id == user_id).first()
    if not already_member:
        db.add(TeamMember(team_id=team_id, user_id=user_id))
        db.commit()
    return {"msg": "User added to team successfully"}

@router.get("/teams/{team_id}/members", response_model=List[UserSchema])
def get_team_members(team_id: int, db: Session = Depends(get_db)):
    users = db.query(User).join(TeamMember, User.id == TeamMember.user_id).filter(TeamMember.team_id == team_id).all()
    return users

# --- ATTENDANCE ---
@router.post("/attendance/clock-in", response_model=AttendanceResponse)
def clock_in(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = datetime.date.today()
    existing = db.query(Attendance).filter(
        Attendance.employee_id == current_user.id,
        Attendance.date == today,
        Attendance.clock_out == None
    ).first()
    if existing:
        return existing
        
    db_att = Attendance(employee_id=current_user.id)
    db.add(db_att)
    db.commit()
    db.refresh(db_att)
    return db_att

@router.post("/attendance/clock-out", response_model=AttendanceResponse)
def clock_out(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = datetime.date.today()
    db_att = db.query(Attendance).filter(
        Attendance.employee_id == current_user.id,
        Attendance.date == today,
        Attendance.clock_out == None
    ).first()
    if not db_att:
        raise HTTPException(status_code=400, detail="Not clocked in today or already clocked out")
        
    db_att.clock_out = datetime.datetime.utcnow()
    diff = db_att.clock_out - db_att.clock_in
    db_att.working_hours = round(diff.total_seconds() / 3600.0, 2)
    db.commit()
    db.refresh(db_att)
    return db_att

@router.get("/attendance", response_model=List[AttendanceResponse])
def get_attendance(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    is_hr_or_admin = current_user.role and current_user.role.role_name in ["IT Administrator", "HR"]
    if is_hr_or_admin:
        return db.query(Attendance).order_by(Attendance.clock_in.desc()).all()
    return db.query(Attendance).filter(Attendance.employee_id == current_user.id).order_by(Attendance.clock_in.desc()).all()

# --- LEAVE REQUESTS ---
@router.post("/leaves", response_model=LeaveRequestResponse)
def request_leave(leave: LeaveRequestCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_leave = LeaveRequest(
        employee_id=current_user.id,
        leave_type=leave.leave_type,
        start_date=leave.start_date,
        end_date=leave.end_date,
        reason=leave.reason,
        status="Pending"
    )
    db.add(db_leave)
    db.commit()
    db.refresh(db_leave)
    return db_leave

@router.get("/leaves", response_model=List[LeaveRequestResponse])
def get_leaves(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    role_name = current_user.role.role_name if current_user.role else ""
    if role_name in ["IT Administrator", "HR"]:
        return db.query(LeaveRequest).order_by(LeaveRequest.created_at.desc()).all()
    elif role_name == "Manager":
        return db.query(LeaveRequest).join(User, LeaveRequest.employee_id == User.id).filter(
            User.department_id == current_user.department_id
        ).order_by(LeaveRequest.created_at.desc()).all()
    else:
        return db.query(LeaveRequest).filter(LeaveRequest.employee_id == current_user.id).order_by(LeaveRequest.created_at.desc()).all()

@router.post("/leaves/{leave_id}/approve")
def approve_leave(leave_id: int, approve: bool, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    leave = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")
        
    role_name = current_user.role.role_name if current_user.role else ""
    if role_name not in ["IT Administrator", "HR", "Manager"]:
        raise HTTPException(status_code=403, detail="Not authorized to approve leaves")
        
    if approve:
        leave.status = "Approved"
    else:
        leave.status = "Rejected"
    leave.approved_by = current_user.id
    db.commit()
    log_action(db, current_user.id, f"Leave request {leave_id} marked as {leave.status}", "LeaveRequest", leave_id)
    return {"msg": f"Leave request status: {leave.status}"}

# --- FILES ---
@router.post("/files", response_model=FileResponse)
def record_file(file: FileResponse, db: Session = Depends(get_db)):
    db_file = File(
        id=file.id,
        file_name=file.file_name,
        file_url=file.file_url,
        uploaded_by=file.uploaded_by,
        department_id=file.department_id,
        project_id=file.project_id,
        assignment_id=file.assignment_id
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file

@router.get("/files", response_model=List[FileResponse])
def get_files(db: Session = Depends(get_db)):
    return db.query(File).all()

# --- ANNOUNCEMENTS ---
@router.post("/announcements", response_model=AnnouncementResponse)
def create_announcement(ann: AnnouncementCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    is_admin = current_user.role and current_user.role.role_name == "IT Administrator"
    is_hr = current_user.role and current_user.role.role_name == "HR"
    is_pm = current_user.role and current_user.role.role_name == "Project Manager"
    is_mgr = current_user.role and current_user.role.role_name == "Manager"
    
    if not (is_admin or is_hr or is_pm or is_mgr):
        raise HTTPException(status_code=403, detail="Only Admins, HR, PMs or Managers can create announcements")
        
    db_ann = Announcement(
        title=ann.title,
        content=ann.content,
        target_type=ann.target_type,
        target_id=ann.target_id,
        priority=ann.priority,
        created_by=current_user.id
    )
    db.add(db_ann)
    db.commit()
    db.refresh(db_ann)
    log_action(db, current_user.id, f"Announcement Posted: {ann.title}", "Announcement", db_ann.id)
    return db_ann

@router.get("/announcements", response_model=List[AnnouncementResponse])
def get_announcements(db: Session = Depends(get_db)):
    return db.query(Announcement).order_by(Announcement.created_at.desc()).all()

# --- AUDIT LOGS ---
@router.get("/audit-logs", response_model=List[AuditLogResponse])
def get_audit_logs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).all()

# --- LOGIN HISTORY ---
@router.get("/login-history", response_model=List[AuditLogResponse])
def get_login_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.role or current_user.role.role_name != "IT Administrator":
        raise HTTPException(status_code=403, detail="Only IT Administrators can access login history")
    return db.query(AuditLog).filter(AuditLog.action.like("%Login%")).order_by(AuditLog.created_at.desc()).all()

# --- COMPANY SETTINGS ---
@router.get("/settings")
def get_settings(db: Session = Depends(get_db)):
    setting = db.query(CompanySetting).first()
    if not setting:
        setting = CompanySetting(company_name="Aspire Systems", timezone="UTC", theme="Dark", working_hours=8.0)
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return [
        {"key": "COMPANY_NAME", "value": setting.company_name},
        {"key": "COMPANY_LOGO", "value": setting.company_logo or ""},
        {"key": "WORKING_HOURS", "value": str(setting.working_hours)},
        {"key": "TIMEZONE", "value": setting.timezone},
        {"key": "THEME", "value": setting.theme}
    ]

@router.post("/settings")
def set_setting(data: dict, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.role or current_user.role.role_name != "IT Administrator":
        raise HTTPException(status_code=403, detail="Only IT Administrators can edit settings")
    
    key = data.get("key")
    value = data.get("value")
    
    setting = db.query(CompanySetting).first()
    if not setting:
        setting = CompanySetting(company_name="Aspire Systems")
        db.add(setting)
        
    if key == "COMPANY_NAME":
        setting.company_name = value
    elif key == "COMPANY_LOGO":
        setting.company_logo = value
    elif key == "WORKING_HOURS":
        try:
            setting.working_hours = float(value)
        except ValueError:
            pass
    elif key == "TIMEZONE":
        setting.timezone = value
    elif key == "THEME":
        setting.theme = value
        
    db.commit()
    log_action(db, current_user.id, f"Setting Updated: {key}", "CompanySetting", setting.id)
    return {"key": key, "value": value}

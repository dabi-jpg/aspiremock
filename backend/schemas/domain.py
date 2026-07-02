from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date

class RoleBase(BaseModel):
    role_name: str

class Role(RoleBase):
    id: int
    class Config:
        from_attributes = True

class DepartmentBase(BaseModel):
    department_name: str
    description: Optional[str] = None
    manager_id: Optional[int] = None

class Department(DepartmentBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

class UserBase(BaseModel):
    full_name: str

class UserCreate(UserBase):
    role_id: Optional[int] = None
    department_id: Optional[int] = None

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    designation: Optional[str] = None
    profile_picture: Optional[str] = None
    status: Optional[str] = None
    role_id: Optional[int] = None
    department_id: Optional[int] = None
    is_active: Optional[bool] = None

class User(UserBase):
    id: int
    employee_id: str
    phone: Optional[str] = None
    designation: Optional[str] = None
    profile_picture: Optional[str] = None
    status: str
    is_active: bool
    must_change_password: bool
    role_id: Optional[int] = None
    department_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None
    role: Optional[Role] = None
    department: Optional[Department] = None
    class Config:
        from_attributes = True

class UserCreateResponse(User):
    temp_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

# Teams
class TeamCreate(BaseModel):
    team_name: str
    department_id: int
    team_lead: Optional[int] = None
    description: Optional[str] = None

class TeamResponse(BaseModel):
    id: int
    team_name: str
    department_id: int
    team_lead: Optional[int] = None
    description: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

# Projects
class ProjectCreate(BaseModel):
    project_name: str
    description: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: str = "Normal"
    status: str = "Planning"
    department_id: Optional[int] = None

class ProjectResponse(BaseModel):
    id: int
    project_name: str
    description: Optional[str] = None
    project_manager: Optional[int] = None
    department_id: Optional[int] = None
    priority: str
    status: str
    deadline: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class ProjectMemberAdd(BaseModel):
    user_id: int

# Assignments
class AssignmentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "Normal"
    deadline: Optional[datetime] = None
    assigned_to: Optional[int] = None
    project_id: Optional[int] = None

class AssignmentUpdate(BaseModel):
    status: str  # Pending, In Progress, Completed, Overdue

class AssignmentResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    priority: str
    deadline: Optional[datetime] = None
    status: str
    assigned_by: Optional[int] = None
    assigned_to: Optional[int] = None
    project_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

# Chats
class ChatCreate(BaseModel):
    chat_name: Optional[str] = None
    chat_type: str = "Direct"  # Direct, Department, Team, Project

class ChatResponse(BaseModel):
    id: int
    chat_name: Optional[str] = None
    chat_type: str
    created_by: Optional[int] = None
    created_at: datetime
    class Config:
        from_attributes = True

class ChatMemberAdd(BaseModel):
    user_id: int

class MessageCreate(BaseModel):
    chat_id: Optional[int] = None
    receiver_id: Optional[int] = None  # direct messaging support
    content: str

class MessageResponse(BaseModel):
    id: int
    chat_id: int
    sender_id: int
    content: str
    attachment_url: Optional[str] = None
    edited: bool
    created_at: datetime
    class Config:
        from_attributes = True

# Announcements
class AnnouncementCreate(BaseModel):
    title: str
    content: str
    target_type: str = "Company"  # Company, Department, Team, Project
    target_id: Optional[int] = None
    priority: str = "Normal"  # Normal, Important, Emergency

class AnnouncementResponse(BaseModel):
    id: int
    title: str
    content: str
    created_by: int
    target_type: str
    target_id: Optional[int] = None
    priority: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    class Config:
        from_attributes = True

# Notifications
class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime
    class Config:
        from_attributes = True

# Attendance
class AttendanceResponse(BaseModel):
    id: int
    employee_id: int
    clock_in: datetime
    clock_out: Optional[datetime] = None
    working_hours: float
    date: date
    class Config:
        from_attributes = True

# Leaves
class LeaveRequestCreate(BaseModel):
    leave_type: str  # Casual, Sick, Earned, Work From Home
    reason: Optional[str] = None
    start_date: date
    end_date: date

class LeaveRequestResponse(BaseModel):
    id: int
    employee_id: int
    leave_type: str
    reason: Optional[str] = None
    start_date: date
    end_date: date
    status: str
    approved_by: Optional[int] = None
    created_at: datetime
    employee: Optional[User] = None
    class Config:
        from_attributes = True

# Files
class FileResponse(BaseModel):
    id: int
    file_name: str
    file_url: str
    uploaded_by: Optional[int] = None
    department_id: Optional[int] = None
    project_id: Optional[int] = None
    assignment_id: Optional[int] = None
    uploaded_at: datetime
    class Config:
        from_attributes = True

# Audit Logs
class AuditLogResponse(BaseModel):
    id: int
    performed_by: Optional[int] = None
    action: str
    entity: Optional[str] = None
    entity_id: Optional[int] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

# Settings
class CompanySettingCreate(BaseModel):
    company_name: str
    company_logo: Optional[str] = None
    working_hours: float = 8.0
    timezone: str = "UTC"
    theme: str = "Dark"

class CompanySettingResponse(BaseModel):
    id: int
    company_name: str
    company_logo: Optional[str] = None
    working_hours: float
    timezone: str
    theme: str
    class Config:
        from_attributes = True

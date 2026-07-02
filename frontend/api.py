import requests

BASE_URL = "http://localhost:8000"
TOKEN = None
CURRENT_USER = None

# In-memory client-side cache
_USERS_CACHE = None
_DEPTS_CACHE = None
_TEAMS_CACHE = None

def clear_cache():
    global _USERS_CACHE, _DEPTS_CACHE, _TEAMS_CACHE
    _USERS_CACHE = None
    _DEPTS_CACHE = None
    _TEAMS_CACHE = None

def get_headers():
    global TOKEN
    headers = {}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    return headers

def login(emp_id, password):
    global TOKEN
    try:
        res = requests.post(
            f"{BASE_URL}/auth/token",
            data={"username": emp_id, "password": password}
        )
        if res.status_code == 200:
            TOKEN = res.json()["access_token"]
            clear_cache()
            return fetch_user()
        print(f"Login failed. Status code: {res.status_code}, Response: {res.text}")
        return False
    except Exception as e:
        print("Login error:", e)
        return False

def fetch_user():
    global CURRENT_USER
    if not TOKEN:
        return False
    try:
        res = requests.get(f"{BASE_URL}/users/me", headers=get_headers())
        if res.status_code == 200:
            CURRENT_USER = res.json()
            return True
    except Exception as e:
        print("Fetch user error:", e)
    return False

# --- USER MANAGEMENT ---
def get_users(force_refresh=False):
    global _USERS_CACHE
    if _USERS_CACHE is None or force_refresh:
        try:
            res = requests.get(f"{BASE_URL}/users/", headers=get_headers())
            if res.status_code == 200:
                _USERS_CACHE = res.json()
        except Exception as e:
            print("Get users error:", e)
            return []
    return _USERS_CACHE or []

def create_user(data):
    # Align payload fields
    mapped_data = data.copy()
    if "dept_id" in mapped_data:
        mapped_data["department_id"] = mapped_data.pop("dept_id")
    try:
        res = requests.post(f"{BASE_URL}/users/", json=mapped_data, headers=get_headers())
        if res.status_code == 200:
            clear_cache()
            return res.json()
        print(f"Create user failed. Status code: {res.status_code}, Response: {res.text}")
    except Exception as e:
        print("Create user error:", e)
    return None

def update_user(user_id, data):
    mapped_data = data.copy()
    if "dept_id" in mapped_data:
        mapped_data["department_id"] = mapped_data.pop("dept_id")
    try:
        res = requests.put(f"{BASE_URL}/users/{user_id}", json=mapped_data, headers=get_headers())
        if res.status_code == 200:
            clear_cache()
            return res.json()
    except Exception as e:
        print("Update user error:", e)
    return None

def delete_user(user_id):
    try:
        res = requests.delete(f"{BASE_URL}/users/{user_id}", headers=get_headers())
        if res.status_code == 200:
            clear_cache()
            return True
        return False
    except Exception as e:
        print("Delete user error:", e)
    return False

def reset_password(user_id):
    try:
        res = requests.post(f"{BASE_URL}/users/{user_id}/reset-password", headers=get_headers())
        if res.status_code == 200:
            clear_cache()
            return res.json()
    except Exception as e:
        print("Reset password error:", e)
    return None

def change_password(old_password, new_password):
    try:
        res = requests.post(
            f"{BASE_URL}/auth/change-password",
            json={"old_password": old_password, "new_password": new_password},
            headers=get_headers()
        )
        return res.status_code == 200
    except Exception as e:
        print("Change password error:", e)
    return False

# --- DEPARTMENTS & TEAMS ---
def get_departments(force_refresh=False):
    global _DEPTS_CACHE
    if _DEPTS_CACHE is None or force_refresh:
        try:
            res = requests.get(f"{BASE_URL}/features/departments", headers=get_headers())
            if res.status_code == 200:
                _DEPTS_CACHE = res.json()
        except Exception as e:
            print("Get departments error:", e)
            return []
    return _DEPTS_CACHE or []

def create_department(name):
    # Align: backend expects Department schema with department_name
    try:
        res = requests.post(
            f"{BASE_URL}/features/departments",
            json={"department_name": name},
            headers=get_headers()
        )
        if res.status_code == 200:
            clear_cache()
            return res.json()
    except Exception as e:
        print("Create department error:", e)
    return None

def get_teams(force_refresh=False):
    global _TEAMS_CACHE
    if _TEAMS_CACHE is None or force_refresh:
        try:
            res = requests.get(f"{BASE_URL}/features/teams", headers=get_headers())
            if res.status_code == 200:
                _TEAMS_CACHE = res.json()
        except Exception as e:
            print("Get teams error:", e)
            return []
    return _TEAMS_CACHE or []

def create_team(name, dept_id=None):
    # Align: backend expects team_name and department_id
    try:
        res = requests.post(
            f"{BASE_URL}/features/teams",
            json={"team_name": name, "department_id": dept_id},
            headers=get_headers()
        )
        if res.status_code == 200:
            clear_cache()
            return res.json()
    except Exception as e:
        print("Create team error:", e)
    return None

def add_team_member(team_id, user_id):
    try:
        res = requests.post(f"{BASE_URL}/features/teams/{team_id}/members", params={"user_id": user_id}, headers=get_headers())
        if res.status_code == 200:
            clear_cache()
            return True
        return False
    except Exception as e:
        print("Add team member error:", e)
    return False

def get_team_members(team_id):
    try:
        res = requests.get(f"{BASE_URL}/features/teams/{team_id}/members", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get team members error:", e)
    return []

# --- PROJECTS ---
def get_projects():
    try:
        res = requests.get(f"{BASE_URL}/projects/", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get projects error:", e)
    return []

def create_project(name, description, deadline=None, priority="Normal", status="Planning", dept_id=None):
    # Align: project_name and department_id
    data = {
        "project_name": name,
        "description": description,
        "deadline": deadline,
        "priority": priority,
        "status": status,
        "department_id": dept_id
    }
    try:
        res = requests.post(f"{BASE_URL}/projects/", json=data, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Create project error:", e)
    return None

def update_project(project_id, name, description, deadline=None, priority="Normal", status="Planning", dept_id=None):
    # Align: project_name and department_id
    data = {
        "project_name": name,
        "description": description,
        "deadline": deadline,
        "priority": priority,
        "status": status,
        "department_id": dept_id
    }
    try:
        res = requests.put(f"{BASE_URL}/projects/{project_id}", json=data, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Update project error:", e)
    return None

def add_project_member(project_id, user_id, role="Member"):
    # Align: project_members table does not have a role column
    try:
        res = requests.post(f"{BASE_URL}/projects/{project_id}/members", json={"user_id": user_id}, headers=get_headers())
        return res.status_code == 200
    except Exception as e:
        print("Add project member error:", e)
    return False

def get_project_members(project_id):
    try:
        res = requests.get(f"{BASE_URL}/projects/{project_id}/members", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get project members error:", e)
    return []

def delete_project(project_id):
    try:
        res = requests.delete(f"{BASE_URL}/projects/{project_id}", headers=get_headers())
        return res.status_code == 200
    except Exception as e:
        print("Delete project error:", e)
    return False

# --- ASSIGNMENTS ---
def get_assignments():
    try:
        res = requests.get(f"{BASE_URL}/assignments/", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get assignments error:", e)
    return []

def create_assignment(title, description, priority="Normal", deadline=None, assigned_to=None, project_id=None):
    data = {
        "title": title,
        "description": description,
        "priority": priority,
        "deadline": deadline,
        "assigned_to": assigned_to,
        "project_id": project_id
    }
    try:
        res = requests.post(f"{BASE_URL}/assignments/", json=data, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Create assignment error:", e)
    return None

def update_assignment_status(assignment_id, status):
    try:
        res = requests.put(f"{BASE_URL}/assignments/{assignment_id}", json={"status": status}, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Update assignment status error:", e)
    return None

# --- CHATS ---
def get_chat_rooms():
    try:
        res = requests.get(f"{BASE_URL}/chat/rooms", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get chat rooms error:", e)
    return []

def create_chat_room(name, type="Direct"):
    # Align: chat_name and chat_type. Capitalize type.
    chat_type = type.capitalize()
    try:
        res = requests.post(
            f"{BASE_URL}/chat/rooms",
            json={"chat_name": name, "chat_type": chat_type},
            headers=get_headers()
        )
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Create chat room error:", e)
    return None

def get_room_messages(chat_id):
    try:
        res = requests.get(f"{BASE_URL}/chat/rooms/{chat_id}/messages", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get room messages error:", e)
    return []

def send_room_message(chat_id, content):
    try:
        res = requests.post(f"{BASE_URL}/chat/", json={"chat_id": chat_id, "content": content}, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Send room message error:", e)
    return None

def send_direct_message(receiver_id, content):
    try:
        res = requests.post(f"{BASE_URL}/chat/", json={"receiver_id": receiver_id, "content": content}, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Send direct message error:", e)
    return None

def get_direct_messages(user_id):
    try:
        res = requests.get(f"{BASE_URL}/chat/{user_id}", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get direct messages error:", e)
    return []

# --- ATTENDANCE ---
def clock_in():
    try:
        res = requests.post(f"{BASE_URL}/features/attendance/clock-in", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Clock in error:", e)
    return None

def clock_out():
    try:
        res = requests.post(f"{BASE_URL}/features/attendance/clock-out", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Clock out error:", e)
    return None

def get_attendance():
    try:
        res = requests.get(f"{BASE_URL}/features/attendance", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get attendance error:", e)
    return []

# --- LEAVES ---
def submit_leave_request(leave_type, start_date, end_date, reason=""):
    data = {
        "leave_type": leave_type,
        "start_date": start_date,
        "end_date": end_date,
        "reason": reason
    }
    try:
        res = requests.post(f"{BASE_URL}/features/leaves", json=data, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Submit leave request error:", e)
    return None

def get_leave_requests():
    try:
        res = requests.get(f"{BASE_URL}/features/leaves", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get leave requests error:", e)
    return []

def approve_leave_request(leave_id, approve=True):
    try:
        res = requests.post(f"{BASE_URL}/features/leaves/{leave_id}/approve", params={"approve": approve}, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Approve leave request error:", e)
    return None

# --- ANNOUNCEMENTS ---
def create_announcement(title, content, type="Company", entity_id=None, priority="Normal"):
    data = {
        "title": title,
        "content": content,
        "target_type": type,
        "target_id": entity_id,
        "priority": priority
    }
    try:
        res = requests.post(f"{BASE_URL}/features/announcements", json=data, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Create announcement error:", e)
    return None

def get_announcements():
    try:
        res = requests.get(f"{BASE_URL}/features/announcements", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get announcements error:", e)
    return []

# --- AUDIT & SETTINGS ---
def get_audit_logs():
    try:
        res = requests.get(f"{BASE_URL}/features/audit-logs", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get audit logs error:", e)
    return []

def get_login_history():
    try:
        res = requests.get(f"{BASE_URL}/features/login-history", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get login history error:", e)
    return []

def get_company_settings():
    try:
        res = requests.get(f"{BASE_URL}/features/settings", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get company settings error:", e)
    return []

def update_company_setting(key, value):
    try:
        res = requests.post(f"{BASE_URL}/features/settings", json={"key": key, "value": value}, headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Update company setting error:", e)
    return None

# --- FAST DASHBOARD STATS ---
def get_dashboard_stats():
    try:
        res = requests.get(f"{BASE_URL}/features/dashboard-stats", headers=get_headers())
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print("Get dashboard stats error:", e)
    return {"assignments_count": 0, "projects_count": 0, "chats_count": 0, "announcements_count": 0}

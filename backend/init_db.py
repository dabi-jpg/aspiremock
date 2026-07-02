from backend.database.session import SessionLocal, engine, Base
from backend.models.domain import User, Role, Department, Permission, RolePermission
from backend.security.auth import get_password_hash

def init_db():
    print("Creating tables in Supabase PostgreSQL if they do not exist...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # 1. Seed Roles
        roles_dict = {}
        for role_name in ["IT Administrator", "HR", "Project Manager", "Manager", "Employee"]:
            r = db.query(Role).filter(Role.role_name == role_name).first()
            if not r:
                r = Role(role_name=role_name)
                db.add(r)
                db.commit()
                db.refresh(r)
            roles_dict[role_name] = r.id
        print("Roles seeded/verified.")

        # 2. Seed Departments
        depts_dict = {}
        for dept_name in ["IT", "HR", "Engineering", "Finance", "Marketing", "Sales", "Operations"]:
            d = db.query(Department).filter(Department.department_name == dept_name).first()
            if not d:
                d = Department(department_name=dept_name)
                db.add(d)
                db.commit()
                db.refresh(d)
            depts_dict[dept_name] = d.id
        print("Departments seeded/verified.")

        # 3. Seed Permissions
        permissions_dict = {}
        perms_list = [
            ("create_user", "Create new employee account"),
            ("delete_user", "Delete employee account"),
            ("edit_user", "Edit employee details"),
            ("assign_role", "Assign roles to employees"),
            ("create_department", "Create company departments"),
            ("manage_departments", "Manage departments and managers"),
            ("create_team", "Create team groups"),
            ("delete_team", "Delete team groups"),
            ("assign_team", "Assign employees to teams"),
            ("create_project", "Create company projects"),
            ("manage_project", "Manage projects and PMs"),
            ("assign_task", "Assign tasks to team members"),
            ("approve_leave", "Approve leave requests"),
            ("send_announcement", "Post announcements"),
            ("view_audit_logs", "View administrative audit logs"),
            ("chat", "Use the company chat system"),
            ("upload_files", "Upload documents and files")
        ]
        for p_name, p_desc in perms_list:
            p = db.query(Permission).filter(Permission.permission_name == p_name).first()
            if not p:
                p = Permission(permission_name=p_name, description=p_desc)
                db.add(p)
                db.commit()
                db.refresh(p)
            permissions_dict[p_name] = p.id
        print("Permissions seeded/verified.")

        # 4. Map Permissions to Roles
        db.query(RolePermission).delete()
        
        # IT Administrator gets all permissions
        for p_id in permissions_dict.values():
            db.add(RolePermission(role_id=roles_dict["IT Administrator"], permission_id=p_id))

        # HR permissions mapping
        hr_perms = ["edit_user", "approve_leave", "send_announcement", "upload_files", "chat"]
        for p_name in hr_perms:
            db.add(RolePermission(role_id=roles_dict["HR"], permission_id=permissions_dict[p_name]))

        # Project Manager permissions mapping
        pm_perms = ["create_project", "manage_project", "assign_task", "upload_files", "chat"]
        for p_name in pm_perms:
            db.add(RolePermission(role_id=roles_dict["Project Manager"], permission_id=permissions_dict[p_name]))

        # Manager permissions mapping
        mgr_perms = ["approve_leave", "send_announcement", "upload_files", "chat"]
        for p_name in mgr_perms:
            db.add(RolePermission(role_id=roles_dict["Manager"], permission_id=permissions_dict[p_name]))

        # Employee permissions mapping
        emp_perms = ["upload_files", "chat"]
        for p_name in emp_perms:
            db.add(RolePermission(role_id=roles_dict["Employee"], permission_id=permissions_dict[p_name]))

        db.commit()
        print("Role-Permission mappings seeded/verified.")

        # 5. Seed single IT Administrator (EMP000001)
        admin_user = db.query(User).filter(User.employee_id == "EMP000001").first()
        if admin_user:
            admin_user.full_name = "Anushree"
            admin_user.role_id = roles_dict["IT Administrator"]
            admin_user.department_id = depts_dict["IT"]
            admin_user.password_hash = get_password_hash("LogitechG402@")
            admin_user.must_change_password = False
            admin_user.status = "Active"
            print("Superuser IT Administrator updated successfully.")
        else:
            admin_user = User(
                employee_id="EMP000001",
                full_name="Anushree",
                role_id=roles_dict["IT Administrator"],
                department_id=depts_dict["IT"],
                password_hash=get_password_hash("LogitechG402@"),
                must_change_password=False,
                phone="000-000-0000",
                designation="System Admin",
                status="Active"
            )
            db.add(admin_user)
            print("Superuser IT Administrator created successfully.")
        db.commit()
        print("Employee ID: EMP000001 | Password: LogitechG402@")

    finally:
        db.close()

if __name__ == "__main__":
    init_db()

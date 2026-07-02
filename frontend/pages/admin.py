from nicegui import ui
from frontend import api

def admin_dashboard():
    # Roles & Departments lookup mappings
    ROLES = {
        "IT Administrator": 1,
        "HR": 2,
        "Project Manager": 3,
        "Manager": 4,
        "Employee": 5
    }
    DEPTS = {
        "IT": 1,
        "HR": 2,
        "Engineering": 3,
        "Finance": 4,
        "Marketing": 5,
        "Sales": 6,
        "Operations": 7
    }

    with ui.column().classes('w-full h-full p-4 gap-6 text-white'):
        with ui.row().classes('w-full items-center justify-between'):
            ui.label('IT Administrator Dashboard').classes('text-3xl font-extrabold text-white tracking-wide')
            ui.label('Role-Based Access Control Active').classes('bg-purple-950/60 border border-purple-500/30 text-purple-300 text-[10px] px-3 py-1 rounded-full font-bold uppercase tracking-wider')

        # Tab interface
        with ui.tabs().classes('w-full bg-[#0B0B0D] rounded-xl border border-slate-800/60 p-1') as tabs:
            users_tab = ui.tab('Users', icon='people')
            depts_tab = ui.tab('Depts & Teams', icon='lan')
            ann_tab = ui.tab('Announcements', icon='campaign')
            logs_tab = ui.tab('Audit Logs', icon='history_toggle_off')
            settings_tab = ui.tab('Settings', icon='settings')

        with ui.tab_panels(tabs, value=users_tab).classes('w-full bg-transparent p-0 mt-4'):
            # --- USERS TAB ---
            with ui.tab_panel(users_tab):
                with ui.row().classes('w-full gap-6 no-wrap items-start'):
                    # Create User Panel
                    with ui.card().classes('w-96 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4'):
                        ui.label('Register New Employee').classes('text-xl font-bold text-white mb-2')
                        emp_name = ui.input('Full Name').classes('w-full').props('outlined dark label-color=purple color=purple')
                        emp_desig = ui.input('Designation').classes('w-full').props('outlined dark label-color=purple color=purple')
                        emp_phone = ui.input('Phone Number').classes('w-full').props('outlined dark label-color=purple color=purple')
                        
                        role_sel = ui.select(list(ROLES.keys()), label='Assign Role', value='Employee').classes('w-full').props('outlined dark label-color=purple color=purple')
                        dept_sel = ui.select(list(DEPTS.keys()), label='Assign Department', value='Engineering').classes('w-full').props('outlined dark label-color=purple color=purple')
                        
                        result_lbl = ui.label('').classes('text-red-400 text-sm hidden')

                        def create_emp():
                            if not emp_name.value:
                                result_lbl.set_text('Name is required').classes(remove='hidden')
                                return
                            
                            res = api.create_user({
                                "full_name": emp_name.value,
                                "role_id": ROLES[role_sel.value],
                                "dept_id": DEPTS[dept_sel.value]
                            })
                            if res:
                                # Update designate & phone
                                api.update_user(res['id'], {
                                    "designation": emp_desig.value,
                                    "phone": emp_phone.value
                                })
                                
                                with ui.dialog() as dialog, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl w-96 gap-4'):
                                    ui.label('Employee Created Successfully').classes('text-xl font-bold text-purple-400')
                                    with ui.column().classes('w-full bg-slate-900/60 p-4 rounded-xl border border-slate-800 font-mono gap-1'):
                                        ui.label(f"Employee ID:").classes('text-[10px] text-gray-500 font-sans')
                                        ui.label(f"{res['employee_id']}").classes('text-lg font-bold text-white mb-2')
                                        
                                        ui.label(f"Temporary Password:").classes('text-[10px] text-gray-500 font-sans')
                                        ui.label(f"{res['temp_password']}").classes('text-lg font-bold text-yellow-400')
                                    ui.label('No email has been sent. Please share these credentials securely.').classes('text-xs text-gray-400 text-center')
                                    ui.button('Done', on_click=lambda: [dialog.close(), refresh_directory()]).classes('bg-[#A352D5] text-white w-full py-2 rounded-xl')
                                dialog.open()
                                
                                emp_name.set_value('')
                                emp_desig.set_value('')
                                emp_phone.set_value('')
                                result_lbl.classes('hidden')
                            else:
                                result_lbl.set_text('Error creating user').classes(remove='hidden')

                        ui.button('Register Employee', on_click=create_emp).classes('w-full py-3 bg-[#A352D5] hover:bg-[#b56ae6] text-white font-bold rounded-xl mt-2')

                    # Employee Directory
                    with ui.card().classes('flex-1 bg-[#18181C] p-6 border border-slate-800 rounded-2xl'):
                        ui.label('Employee Directory').classes('text-xl font-bold text-white mb-4')
                        
                        directory_container = ui.column().classes('w-full gap-3')
                        
                        def refresh_directory():
                            directory_container.clear()
                            users = api.get_users()
                            if not users:
                                with directory_container:
                                    ui.label('No employees registered.').classes('text-gray-500 italic')
                                return
                            
                            with directory_container:
                                for u in users:
                                    with ui.row().classes('w-full justify-between items-center p-3 hover:bg-slate-800/30 rounded-xl border border-slate-800/40 transition-colors duration-200'):
                                        with ui.column().classes('gap-0.5'):
                                            ui.label(u['full_name']).classes('font-bold text-white')
                                            with ui.row().classes('gap-2 items-center text-xs text-gray-400'):
                                                ui.label(u['employee_id']).classes('bg-slate-900 px-2 py-0.5 rounded font-mono text-purple-300 font-bold')
                                                ui.label(f"Role: {u.get('role', {}).get('role_name') or 'N/A'}")
                                                ui.label(f"Dept: {u.get('department', {}).get('department_name') or 'N/A'}")
                                        
                                        with ui.row().classes('gap-2 items-center'):
                                            # Status Toggle
                                            status_color = 'green' if u['is_active'] else 'red'
                                            status_text = 'Active' if u['is_active'] else 'Disabled'
                                            
                                            def toggle_status(user=u):
                                                api.update_user(user['id'], {"is_active": not user['is_active']})
                                                refresh_directory()
                                                ui.notify(f"User status updated", color='blue')
                                                
                                            ui.button(status_text, color=status_color, on_click=toggle_status).classes('text-xs px-2.5 py-1 rounded-lg text-white font-bold')
                                            
                                            # Reset Password
                                            def reset_pw(user=u):
                                                res = api.reset_password(user['id'])
                                                if res:
                                                    with ui.dialog() as diag, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl gap-4'):
                                                        ui.label('Password Reset Success').classes('text-xl font-bold text-yellow-400')
                                                        ui.label(f"Temp Password for {user['full_name']}:").classes('text-sm')
                                                        ui.label(res['temp_password']).classes('text-xl font-mono bg-slate-900 p-3 rounded text-center w-full font-bold text-white')
                                                        ui.button('Close', on_click=diag.close).classes('bg-blue-600 text-white w-full')
                                                    diag.open()
                                                else:
                                                    ui.notify('Reset failed', color='red')
                                                    
                                            ui.button(icon='lock_reset', color='orange', on_click=reset_pw).classes('text-white p-2 min-w-0 rounded-lg').props('dense flat')
                                            
                                            # Delete User
                                            def delete_u(user=u):
                                                with ui.dialog() as diag, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl gap-4'):
                                                    ui.label('Confirm Deletion').classes('text-lg font-bold text-red-400')
                                                    ui.label(f"Are you sure you want to delete {user['full_name']} ({user['employee_id']})? This action is permanent.").classes('text-sm text-gray-300')
                                                    with ui.row().classes('w-full justify-end gap-2'):
                                                        ui.button('Cancel', on_click=diag.close).classes('bg-slate-700 text-white')
                                                        def do_delete():
                                                            if api.delete_user(user['id']):
                                                                ui.notify('Employee deleted', color='green')
                                                                refresh_directory()
                                                            else:
                                                                ui.notify('Failed to delete employee', color='red')
                                                            diag.close()
                                                        ui.button('Delete', color='red', on_click=do_delete).classes('text-white')
                                                diag.open()
                                                
                                            ui.button(icon='delete', color='red', on_click=delete_u).classes('text-white p-2 min-w-0 rounded-lg').props('dense flat')

                        refresh_directory()

            # --- DEPARTMENTS & TEAMS TAB ---
            with ui.tab_panel(depts_tab):
                with ui.row().classes('w-full gap-6 no-wrap items-start'):
                    # Create Department
                    with ui.card().classes('w-80 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4'):
                        ui.label('Create Department').classes('text-lg font-bold mb-2')
                        dept_name_in = ui.input('Department Name').classes('w-full').props('outlined dark label-color=purple color=purple')
                        
                        def add_dept():
                            if dept_name_in.value:
                                if api.create_department(dept_name_in.value):
                                    ui.notify('Department created', color='green')
                                    dept_name_in.set_value('')
                                    refresh_depts_teams()
                                else:
                                    ui.notify('Failed to create department', color='red')
                        ui.button('Create', on_click=add_dept).classes('w-full bg-[#A352D5] text-white py-2 rounded-xl')

                    # Create Team & Add Member
                    with ui.card().classes('flex-1 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-6'):
                        ui.label('Teams and Assignments').classes('text-lg font-bold')
                        
                        with ui.row().classes('w-full gap-4 items-center'):
                            team_name_in = ui.input('Team Name').classes('flex-1').props('outlined dark label-color=purple color=purple')
                            team_dept_sel = ui.select(list(DEPTS.keys()), label='Team Department', value='Engineering').classes('w-48').props('outlined dark label-color=purple color=purple')
                            
                            def add_team():
                                if team_name_in.value:
                                    if api.create_team(team_name_in.value, DEPTS[team_dept_sel.value]):
                                        ui.notify('Team created', color='green')
                                        team_name_in.set_value('')
                                        refresh_depts_teams()
                                    else:
                                        ui.notify('Failed to create team', color='red')
                            ui.button('Create Team', on_click=add_team).classes('bg-[#A352D5] text-white py-3 px-6 rounded-xl')

                        ui.label('Assign Member to Team').classes('font-bold border-t border-slate-800 pt-4 mt-2')
                        with ui.row().classes('w-full gap-4 items-center'):
                            teams_dropdown = ui.select({}, label='Select Team').classes('flex-1').props('outlined dark label-color=purple color=purple')
                            users_dropdown = ui.select({}, label='Select Employee').classes('flex-1').props('outlined dark label-color=purple color=purple')
                            
                            def assign_to_team():
                                if teams_dropdown.value and users_dropdown.value:
                                    if api.add_team_member(int(teams_dropdown.value), int(users_dropdown.value)):
                                        ui.notify('Member assigned to team', color='green')
                                        refresh_depts_teams()
                                    else:
                                        ui.notify('Failed to assign member', color='red')
                            ui.button('Assign Member', on_click=assign_to_team).classes('bg-green-600 text-white py-3 px-6 rounded-xl')

                        team_members_container = ui.column().classes('w-full gap-2 border-t border-slate-800 pt-4')

                        def refresh_depts_teams():
                            # Refresh dropdowns
                            teams = api.get_teams()
                            users = api.get_users()
                            
                            teams_dropdown.set_options({t['id']: t['team_name'] for t in teams})
                            users_dropdown.set_options({u['id']: f"{u['full_name']} ({u['employee_id']})" for u in users})
                            
                            # Render team memberships
                            team_members_container.clear()
                            with team_members_container:
                                ui.label('Current Team Alignments:').classes('text-sm font-bold text-gray-400')
                                for t in teams:
                                    members = api.get_team_members(t['id'])
                                    with ui.row().classes('w-full justify-between items-center bg-slate-900/40 p-2.5 rounded-xl border border-slate-800/40'):
                                        ui.label(t['team_name']).classes('font-bold text-white')
                                        member_names = ", ".join([m['full_name'] for m in members]) if members else "No members"
                                        ui.label(member_names).classes('text-xs text-gray-400 truncate max-w-md')

                        refresh_depts_teams()

            # --- ANNOUNCEMENTS TAB ---
            with ui.tab_panel(ann_tab):
                with ui.card().classes('w-full max-w-2xl bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4 mx-auto'):
                    ui.label('Post Company Announcement').classes('text-xl font-bold mb-2')
                    ann_title = ui.input('Title').classes('w-full').props('outlined dark label-color=purple color=purple')
                    ann_content = ui.textarea('Content').classes('w-full h-32').props('outlined dark label-color=purple color=purple')
                    
                    with ui.row().classes('w-full gap-4'):
                        ann_priority = ui.select(['Normal', 'Important', 'Emergency'], label='Priority', value='Normal').classes('flex-1').props('outlined dark label-color=purple color=purple')
                        ann_scope = ui.select(['Company', 'Department'], label='Scope', value='Company').classes('flex-1').props('outlined dark label-color=purple color=purple')

                    def post_announcement():
                        if not ann_title.value or not ann_content.value:
                            ui.notify('Title and content required', color='red')
                            return
                        res = api.create_announcement(
                            title=ann_title.value,
                            content=ann_content.value,
                            type=ann_scope.value,
                            priority=ann_priority.value
                        )
                        if res:
                            ui.notify('Announcement posted successfully!', color='green')
                            ann_title.set_value('')
                            ann_content.set_value('')
                        else:
                            ui.notify('Failed to post announcement', color='red')

                    ui.button('Publish Announcement', on_click=post_announcement).classes('w-full bg-[#A352D5] text-white py-3 rounded-xl font-bold')

            # --- AUDIT LOGS TAB ---
            with ui.tab_panel(logs_tab):
                with ui.card().classes('w-full bg-[#18181C] p-6 border border-slate-800 rounded-2xl'):
                    ui.label('System Audit Logs').classes('text-xl font-bold text-white mb-4')
                    
                    logs_area = ui.column().classes('w-full gap-2 max-h-[500px] overflow-y-auto')
                    
                    def refresh_logs():
                        logs_area.clear()
                        logs = api.get_audit_logs()
                        with logs_area:
                            if not logs:
                                ui.label('No audit logs recorded.').classes('text-gray-500 italic')
                            else:
                                for log in logs:
                                    with ui.row().classes('w-full justify-between items-center text-xs p-2 bg-slate-900/30 rounded border border-slate-800/40'):
                                        ui.label(log['created_at']).classes('text-gray-500 font-mono')
                                        ui.label(log['action']).classes('text-white font-bold flex-1 ml-4')
                                        ui.label(f"User ID: {log['performed_by']}").classes('bg-slate-800 px-2 py-0.5 rounded text-gray-400')

                    ui.button('Refresh Logs', on_click=refresh_logs).classes('mb-4 bg-blue-600 text-white')
                    refresh_logs()

            # --- SETTINGS TAB ---
            with ui.tab_panel(settings_tab):
                with ui.card().classes('w-full max-w-xl bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4 mx-auto'):
                    ui.label('Manage Company Settings').classes('text-xl font-bold text-white mb-2')
                    
                    set_key = ui.input('Setting Key (e.g. COMPANY_NAME)').classes('w-full').props('outlined dark label-color=purple color=purple')
                    set_val = ui.input('Setting Value').classes('w-full').props('outlined dark label-color=purple color=purple')
                    
                    settings_list = ui.column().classes('w-full gap-2 border-t border-slate-800 pt-4 mt-2')

                    def refresh_settings():
                        settings_list.clear()
                        settings = api.get_company_settings()
                        with settings_list:
                            ui.label('Active Settings:').classes('text-sm font-bold text-gray-400 mb-1')
                            if not settings:
                                ui.label('No settings registered.').classes('text-gray-500 italic')
                            else:
                                for s in settings:
                                    with ui.row().classes('w-full justify-between items-center bg-slate-900/30 p-2 rounded border border-slate-800/40'):
                                        ui.label(s['key']).classes('font-bold text-white')
                                        ui.label(s['value']).classes('text-gray-400')

                    def save_setting():
                        if set_key.value and set_val.value:
                            if api.update_company_setting(set_key.value, set_val.value):
                                ui.notify('Setting updated', color='green')
                                set_key.set_value('')
                                set_val.set_value('')
                                refresh_settings()
                            else:
                                ui.notify('Failed to save setting', color='red')

                    ui.button('Save Setting', on_click=save_setting).classes('w-full bg-[#A352D5] text-white py-3 rounded-xl')
                    refresh_settings()

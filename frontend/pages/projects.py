from nicegui import ui
from frontend import api
from datetime import datetime

def projects_dashboard():
    # Role permissions
    is_pm = api.CURRENT_USER.get('role', {}).get('role_name') == "Project Manager"
    is_admin = api.CURRENT_USER.get('role', {}).get('role_name') == "IT Administrator"
    can_manage = is_pm or is_admin

    users = api.get_users()
    users_dict = {u['id']: u['full_name'] for u in users}
    teams = api.get_teams()

    with ui.column().classes('w-full h-full p-4 gap-6 text-white'):
        with ui.row().classes('w-full items-center justify-between'):
            ui.label('Project Workspace').classes('text-3xl font-extrabold text-white tracking-wide')
            ui.label(f"User Scope: {api.CURRENT_USER.get('role', {}).get('role_name') or 'N/A'}").classes('bg-slate-900 border border-slate-800 text-gray-400 text-[10px] px-3 py-1 rounded-full font-bold uppercase tracking-wider')

        with ui.row().classes('w-full gap-6 items-start no-wrap'):
            # Left: Projects list
            with ui.card().classes('flex-1 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4'):
                ui.label('Active Projects').classes('text-xl font-bold text-white mb-2')
                
                projects_list_container = ui.column().classes('w-full gap-4')
                
                def refresh_projects():
                    projects_list_container.clear()
                    projects = api.get_projects()
                    with projects_list_container:
                        if not projects:
                            ui.label('No projects defined or assigned.').classes('text-gray-500 italic py-4')
                        else:
                            for p in projects:
                                with ui.column().classes('w-full bg-slate-900/50 p-5 rounded-2xl border border-slate-800/80 gap-3 hover:border-purple-500/40 transition-all duration-300'):
                                    # Header row
                                    with ui.row().classes('w-full justify-between items-start'):
                                        with ui.column().classes('gap-1'):
                                            ui.label(p['project_name']).classes('text-lg font-bold text-white')
                                            if p['description']:
                                                ui.label(p['description']).classes('text-xs text-gray-400 max-w-xl leading-relaxed')
                                        # Badges
                                        with ui.row().classes('gap-2 items-center'):
                                            # Priority
                                            prio_color = 'bg-red-950/60 border border-red-500/30 text-red-300' if p['priority'] == 'High' else 'bg-blue-950/60 border border-blue-500/30 text-blue-300'
                                            ui.label(p['priority']).classes(f'text-[9px] px-2.5 py-0.5 rounded-full font-bold uppercase tracking-wider {prio_color}')
                                            # Status
                                            status_color = 'bg-purple-950/60 border border-purple-500/30 text-purple-300' if p['status'] == 'Planning' else 'bg-green-950/60 border border-green-500/30 text-green-300'
                                            ui.label(p['status']).classes(f'text-[9px] px-2.5 py-0.5 rounded-full font-bold uppercase tracking-wider {status_color}')

                                    # Manager info
                                    manager_name = users_dict.get(p['manager_id'], 'Unassigned')
                                    with ui.row().classes('items-center gap-2 text-xs text-gray-400'):
                                        ui.icon('person', size='xs').classes('text-gray-500')
                                        ui.label(f"Project Manager:").classes('text-gray-500')
                                        ui.label(manager_name).classes('font-bold text-gray-300')
                                        
                                        # Deadline
                                        if p['deadline']:
                                            ui.icon('schedule', size='xs').classes('text-gray-500 ml-3')
                                            ui.label('Deadline:').classes('text-gray-500')
                                            # format iso datetime
                                            dt_str = p['deadline'].split('T')[0] if 'T' in p['deadline'] else p['deadline']
                                            ui.label(dt_str).classes('font-bold text-yellow-400')

                                    # Members list and assignment action
                                    members = api.get_project_members(p['id'])
                                    with ui.row().classes('w-full justify-between items-center border-t border-slate-800/60 pt-3 mt-1'):
                                        with ui.row().classes('items-center gap-1.5'):
                                            ui.label('Team Members:').classes('text-xs text-gray-500 font-medium')
                                            if not members:
                                                ui.label('No members assigned').classes('text-xs text-gray-400 italic')
                                            else:
                                                with ui.row().classes('items-center -space-x-1.5'):
                                                    for m in members:
                                                        initials = "".join([n[0] for n in m['full_name'].split()[:2]]).upper()
                                                        ui.html(f'<div class="w-7 h-7 rounded-full border border-[#18181C] bg-[#1E1B29] text-[9px] font-bold text-purple-300 flex items-center justify-center" title="{m["full_name"]}">{initials}</div>')
                                        
                                        if can_manage:
                                            def show_assign_member(proj_id=p['id']):
                                                with ui.dialog() as diag, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl w-96 gap-4'):
                                                    ui.label('Add Project Member').classes('text-lg font-bold text-white')
                                                    member_sel = ui.select({u['id']: u['full_name'] for u in users}, label='Select User').classes('w-full').props('outlined dark label-color=purple color=purple')
                                                    role_sel = ui.select(['Member', 'Reviewer', 'Developer'], label='Project Role', value='Member').classes('w-full').props('outlined dark label-color=purple color=purple')
                                                    
                                                    def do_add():
                                                        if member_sel.value:
                                                            if api.add_project_member(proj_id, int(member_sel.value), role_sel.value):
                                                                ui.notify('Member added to project', color='green')
                                                                refresh_projects()
                                                            else:
                                                                ui.notify('Error adding member', color='red')
                                                            diag.close()
                                                    ui.button('Add Member', on_click=do_add).classes('w-full bg-[#A352D5] text-white py-2 rounded-xl')
                                                diag.open()

                                            with ui.row().classes('gap-2'):
                                                ui.button('Add Member', icon='add_circle', on_click=show_assign_member).classes('bg-[#1E1B29] border border-purple-500/30 text-purple-300 text-xs py-1.5 px-3 rounded-lg hover:bg-[#A352D5] hover:text-white transition-all duration-300')
                                                
                                                def delete_proj(proj_id=p['id'], name=p['project_name']):
                                                    with ui.dialog() as diag, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl gap-4'):
                                                        ui.label('Delete Project').classes('text-lg font-bold text-red-400')
                                                        ui.label(f"Are you sure you want to delete project '{name}'? This deletes all associated tasks.").classes('text-sm text-gray-300')
                                                        with ui.row().classes('w-full justify-end gap-2'):
                                                            ui.button('Cancel', on_click=diag.close).classes('bg-slate-700 text-white')
                                                            def do_del():
                                                                if api.delete_project(proj_id):
                                                                    ui.notify('Project deleted', color='green')
                                                                    refresh_projects()
                                                                else:
                                                                    ui.notify('Failed to delete project', color='red')
                                                                diag.close()
                                                            ui.button('Delete', color='red', on_click=do_del).classes('text-white')
                                                    diag.open()
                                                ui.button(icon='delete', color='red', on_click=delete_proj).classes('p-2 rounded-lg').props('flat dense')

                refresh_projects()

            # Right: Create Project Form (if authorized)
            if can_manage:
                with ui.card().classes('w-96 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4 shrink-0'):
                    ui.label('Create Project').classes('text-xl font-bold text-white mb-2')
                    proj_name = ui.input('Project Name').classes('w-full').props('outlined dark label-color=purple color=purple')
                    proj_desc = ui.textarea('Description').classes('w-full h-24').props('outlined dark label-color=purple color=purple')
                    
                    # Deadline input
                    deadline_in = ui.input('Deadline (YYYY-MM-DD)').classes('w-full').props('outlined dark label-color=purple color=purple')
                    
                    with ui.row().classes('w-full gap-4'):
                        proj_prio = ui.select(['Low', 'Normal', 'High'], label='Priority', value='Normal').classes('flex-1').props('outlined dark label-color=purple color=purple')
                        proj_stat = ui.select(['Planning', 'In Progress', 'Completed'], label='Status', value='Planning').classes('flex-1').props('outlined dark label-color=purple color=purple')
                    
                    dept_sel = ui.select({d['id']: d['department_name'] for d in api.get_departments()}, label='Assign Department (Optional)').classes('w-full').props('outlined dark label-color=purple color=purple')

                    def create_p():
                        if not proj_name.value:
                            ui.notify('Project name is required', color='red')
                            return
                            
                        dl_iso = None
                        if deadline_in.value:
                            try:
                                dl_iso = datetime.strptime(deadline_in.value, "%Y-%m-%d").isoformat()
                            except ValueError:
                                ui.notify('Invalid date format. Use YYYY-MM-DD.', color='red')
                                return
                        
                        dept_id = int(dept_sel.value) if dept_sel.value else None

                        res = api.create_project(
                            name=proj_name.value,
                            description=proj_desc.value,
                            deadline=dl_iso,
                            priority=proj_prio.value,
                            status=proj_stat.value,
                            dept_id=dept_id
                        )
                        if res:
                            ui.notify('Project created successfully!', color='green')
                            proj_name.set_value('')
                            proj_desc.set_value('')
                            deadline_in.set_value('')
                            dept_sel.set_value(None)
                            refresh_projects()
                        else:
                            ui.notify('Failed to create project', color='red')

                    ui.button('Create Project', on_click=create_p).classes('w-full py-3 bg-[#A352D5] hover:bg-[#b56ae6] text-white font-bold rounded-xl mt-2')

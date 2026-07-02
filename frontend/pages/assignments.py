from nicegui import ui
from frontend import api
from datetime import datetime

def assignments_dashboard():
    # Role permissions
    role_name = api.CURRENT_USER.get('role', {}).get('role_name') or "Employee"
    is_admin = role_name == "IT Administrator"
    is_pm = role_name == "Project Manager"
    is_mgr = role_name == "Manager"
    can_assign = is_admin or is_pm or is_mgr

    users = api.get_users()
    users_dict = {u['id']: u['full_name'] for u in users}
    projects = api.get_projects()
    projects_dict = {p['id']: p['project_name'] for p in projects}

    with ui.column().classes('w-full h-full text-white gap-6 p-4'):
        # Header strip
        with ui.row().classes('w-full items-center justify-between'):
            ui.label('Assignments Workspace').classes('text-3xl font-extrabold text-white tracking-wide')
            if can_assign:
                ui.label('Manager Scope Active').classes('bg-purple-950/60 border border-purple-500/30 text-purple-300 text-[10px] px-3 py-1 rounded-full font-bold uppercase tracking-wider')

        # Main Layout: Board + Create Panel
        with ui.row().classes('w-full gap-6 items-start no-wrap'):
            # Left: Kanban Board
            with ui.column().classes('flex-1 gap-4'):
                board_container = ui.row().classes('w-full gap-4 items-stretch no-wrap')

                def refresh_kanban():
                    board_container.clear()
                    assignments = api.get_assignments()
                    
                    # Split into columns
                    pending_tasks = [t for t in assignments if t['status'] in ['Pending', 'Overdue']]
                    in_progress_tasks = [t for t in assignments if t['status'] == 'In Progress']
                    completed_tasks = [t for t in assignments if t['status'] == 'Completed']

                    columns_data = [
                        ('Pending', pending_tasks, 'bg-rose-500'),
                        ('In Progress', in_progress_tasks, 'bg-indigo-500'),
                        ('Completed', completed_tasks, 'bg-emerald-500')
                    ]

                    with board_container:
                        for col_title, tasks, dot_color in columns_data:
                            # Column container
                            with ui.column().classes('w-1/3 bg-[#0E0E11] p-4 rounded-2xl gap-4 flex flex-col border border-slate-800/40 min-h-[500px] overflow-y-auto no-wrap'):
                                # Header
                                with ui.row().classes('w-full justify-between items-center mb-1 shrink-0'):
                                    with ui.row().classes('items-center gap-2'):
                                        ui.element('div').classes(f'w-2.5 h-2.5 rounded-full {dot_color}')
                                        ui.label(col_title).classes('text-sm font-bold text-white tracking-wide')
                                    ui.label(str(len(tasks))).classes('text-[10px] font-bold text-gray-500 bg-slate-800/60 px-2 py-0.5 rounded-full')

                                # Tasks in column
                                for task in tasks:
                                    # Scope helper
                                    t_id = task['id']
                                    t_title = task['title']
                                    t_desc = task['description'] or ""
                                    t_prio = task['priority']
                                    t_status = task['status']
                                    
                                    with ui.column().classes('w-full bg-[#1E1E22] border border-[#2A2A30] rounded-xl p-4 gap-3 hover:border-[#A352D5] cursor-pointer transition-all duration-300 shadow-md shrink-0').on('click', lambda t=task: open_task_details(t)):
                                        # Tags/Priority Badge
                                        prio_bg = 'bg-red-950/50 border border-red-500/30 text-red-300' if t_prio == 'Important' else ('bg-rose-950/50 border border-rose-500/30 text-rose-300' if t_prio == 'Emergency' else 'bg-blue-950/50 border border-blue-500/30 text-blue-300')
                                        ui.label(t_prio).classes(f'text-[8px] px-2 py-0.5 rounded-full font-bold uppercase tracking-wider {prio_bg}')
                                        
                                        ui.label(t_title).classes('text-sm font-bold text-white leading-snug')
                                        if t_desc:
                                            ui.label(t_desc).classes('text-xs text-gray-400 leading-normal line-clamp-3')
                                            
                                        # Assigner & Assignee initials row
                                        assignee_name = users_dict.get(task['assigned_to'], 'Anyone')
                                        creator_name = users_dict.get(task['assigned_by'], 'Admin')
                                        
                                        with ui.row().classes('w-full justify-between items-center mt-2 pt-2 border-t border-slate-800/40 text-[10px] text-gray-500'):
                                            # Avatars
                                            with ui.row().classes('items-center -space-x-1.5'):
                                                # Assigner
                                                c_init = "".join([n[0] for n in creator_name.split()[:2]]).upper()
                                                ui.html(f'<div class="w-6 h-6 rounded-full border border-[#1E1E22] bg-slate-900 text-[8px] font-bold text-gray-400 flex items-center justify-center" title="Assigned by: {creator_name}">{c_init}</div>')
                                                # Assignee
                                                a_init = "".join([n[0] for n in assignee_name.split()[:2]]).upper()
                                                ui.html(f'<div class="w-6 h-6 rounded-full border border-[#1E1E22] bg-[#A352D5]/20 text-[8px] font-bold text-[#A352D5] flex items-center justify-center" title="Assigned to: {assignee_name}">{a_init}</div>')
                                                
                                            if task['deadline']:
                                                dl_str = task['deadline'].split('T')[0] if 'T' in task['deadline'] else task['deadline']
                                                ui.label(dl_str).classes('text-yellow-500 font-medium')

                # Task interaction dialog
                def open_task_details(task):
                    with ui.dialog() as diag, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl w-96 gap-4'):
                        ui.label(task['title']).classes('text-xl font-bold text-purple-400')
                        if task['description']:
                            ui.label(task['description']).classes('text-sm text-gray-300 bg-slate-900/50 p-3 rounded-xl border border-slate-800')
                            
                        ui.label(f"Priority: {task['priority']}").classes('text-xs text-gray-400')
                        ui.label(f"Assigned To: {users_dict.get(task['assigned_to'], 'Anyone')}").classes('text-xs text-gray-400')
                        
                        # Project Name
                        if task['project_id']:
                            ui.label(f"Linked Project: {projects_dict.get(task['project_id'], 'N/A')}").classes('text-xs text-purple-300 font-bold')

                        ui.label('Transition Status:').classes('text-xs font-bold text-gray-500 uppercase mt-2')
                        status_sel = ui.select(['Pending', 'In Progress', 'Completed'], value=task['status']).classes('w-full').props('outlined dark label-color=purple color=purple')
                        
                        def save_status():
                            if api.update_assignment_status(task['id'], status_sel.value):
                                ui.notify('Status updated', color='green')
                                refresh_kanban()
                            else:
                                ui.notify('Error updating status', color='red')
                            diag.close()
                            
                        ui.button('Save Changes', on_click=save_status).classes('w-full bg-[#A352D5] text-white py-2 rounded-xl mt-2')
                    diag.open()

                refresh_kanban()

            # Right: Create Assignment (Managers only)
            if can_assign:
                with ui.card().classes('w-96 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4 shrink-0'):
                    ui.label('Assign Task').classes('text-xl font-bold text-white mb-2')
                    
                    task_title = ui.input('Task Title').classes('w-full').props('outlined dark label-color=purple color=purple')
                    task_desc = ui.textarea('Description').classes('w-full h-24').props('outlined dark label-color=purple color=purple')
                    
                    # Date input
                    task_deadline = ui.input('Deadline (YYYY-MM-DD)').classes('w-full').props('outlined dark label-color=purple color=purple')
                    
                    task_priority = ui.select(['Normal', 'Important', 'Emergency'], label='Priority', value='Normal').classes('w-full').props('outlined dark label-color=purple color=purple')
                    
                    assignee_sel = ui.select({u['id']: u['full_name'] for u in users}, label='Assign Employee').classes('w-full').props('outlined dark label-color=purple color=purple')
                    proj_sel = ui.select({p['id']: p['project_name'] for p in projects}, label='Link Project (Optional)').classes('w-full').props('outlined dark label-color=purple color=purple')

                    def assign_task():
                        if not task_title.value or not assignee_sel.value:
                            ui.notify('Title and Assignee are required', color='red')
                            return
                            
                        dl_iso = None
                        if task_deadline.value:
                            try:
                                dl_iso = datetime.strptime(task_deadline.value, "%Y-%m-%d").isoformat()
                            except ValueError:
                                ui.notify('Invalid date format. Use YYYY-MM-DD.', color='red')
                                return

                        res = api.create_assignment(
                            title=task_title.value,
                            description=task_desc.value,
                            priority=task_priority.value,
                            deadline=dl_iso,
                            assigned_to=int(assignee_sel.value),
                            project_id=int(proj_sel.value) if proj_sel.value else None
                        )
                        if res:
                            ui.notify('Task assigned successfully!', color='green')
                            task_title.set_value('')
                            task_desc.set_value('')
                            task_deadline.set_value('')
                            assignee_sel.set_value(None)
                            proj_sel.set_value(None)
                            refresh_kanban()
                        else:
                            ui.notify('Failed to assign task', color='red')

                    ui.button('Assign Task', on_click=assign_task).classes('w-full py-3 bg-[#A352D5] hover:bg-[#b56ae6] text-white font-bold rounded-xl mt-2')

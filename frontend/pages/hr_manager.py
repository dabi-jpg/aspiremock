from nicegui import ui
from frontend import api
import datetime

def hr_manager_dashboard():
    role_name = api.CURRENT_USER.get('role', {}).get('role_name') or "Employee"
    is_admin = role_name == "IT Administrator"
    is_hr = role_name == "HR"
    is_mgr = role_name == "Manager"
    
    can_approve = is_admin or is_hr or is_mgr
    can_view_directory = is_admin or is_hr or is_mgr

    users = api.get_users()
    users_dict = {u['id']: u['full_name'] for u in users}

    with ui.column().classes('w-full h-full p-4 gap-6 text-white'):
        with ui.row().classes('w-full items-center justify-between'):
            ui.label('Attendance & HR Portal').classes('text-3xl font-extrabold text-white tracking-wide')
            ui.label(f"Scope: {role_name}").classes('bg-slate-900 border border-slate-800 text-gray-400 text-[10px] px-3 py-1 rounded-full font-bold uppercase tracking-wider')

        with ui.tabs().classes('w-full bg-[#0B0B0D] rounded-xl border border-slate-800/60 p-1') as tabs:
            self_service_tab = ui.tab('Self Service', icon='badge')
            if can_approve:
                approvals_tab = ui.tab('Leave Approvals', icon='fact_check')
            if can_view_directory:
                directory_tab = ui.tab('Attendance Records', icon='assignment_ind')

        with ui.tab_panels(tabs, value=self_service_tab).classes('w-full bg-transparent p-0 mt-4'):
            # --- SELF SERVICE TAB ---
            with ui.tab_panel(self_service_tab):
                with ui.row().classes('w-full gap-6 items-start no-wrap'):
                    # Attendance Punch Card
                    with ui.card().classes('w-80 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4'):
                        ui.label('Clock In / Out').classes('text-xl font-bold text-white mb-2')
                        
                        punch_status = ui.label('Loading status...').classes('text-sm text-gray-400')
                        
                        def update_attendance_status():
                            records = api.get_attendance()
                            today = datetime.date.today().isoformat()
                            active_record = None
                            for r in records:
                                if r['date'] == today and not r['clock_out']:
                                    active_record = r
                                    break
                            
                            if active_record:
                                punch_status.set_text(f"Status: Clocked in since {active_record['clock_in'].split('T')[1][:5] if 'T' in active_record['clock_in'] else active_record['clock_in'][:5]}")
                                clock_in_btn.disable()
                                clock_out_btn.enable()
                            else:
                                punch_status.set_text("Status: Clocked out")
                                clock_in_btn.enable()
                                clock_out_btn.disable()
                                
                        def do_clock_in():
                            if api.clock_in():
                                ui.notify('Successfully clocked in!', color='green')
                                update_attendance_status()
                                refresh_self_history()
                                
                        def do_clock_out():
                            if api.clock_out():
                                ui.notify('Successfully clocked out!', color='green')
                                update_attendance_status()
                                refresh_self_history()

                        clock_in_btn = ui.button('Clock In', icon='login', on_click=do_clock_in).classes('w-full bg-green-600 text-white font-bold py-2.5 rounded-xl')
                        clock_out_btn = ui.button('Clock Out', icon='logout', on_click=do_clock_out).classes('w-full bg-red-600 text-white font-bold py-2.5 rounded-xl')
                        
                        update_attendance_status()

                    # Leave Request Form
                    with ui.card().classes('w-96 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4'):
                        ui.label('Request Time Off').classes('text-xl font-bold text-white mb-2')
                        leave_type = ui.select(['Casual', 'Sick', 'Earned', 'Work From Home'], label='Leave Type', value='Casual').classes('w-full').props('outlined dark label-color=purple color=purple')
                        start_date_in = ui.input('Start Date (YYYY-MM-DD)').classes('w-full').props('outlined dark label-color=purple color=purple')
                        end_date_in = ui.input('End Date (YYYY-MM-DD)').classes('w-full').props('outlined dark label-color=purple color=purple')
                        reason_in = ui.textarea('Reason').classes('w-full h-20').props('outlined dark label-color=purple color=purple')
                        
                        def submit_leave():
                            if not start_date_in.value or not end_date_in.value:
                                ui.notify('Start and End dates are required', color='red')
                                return
                            res = api.submit_leave_request(leave_type.value, start_date_in.value, end_date_in.value, reason_in.value)
                            if res:
                                ui.notify('Leave request submitted successfully!', color='green')
                                start_date_in.set_value('')
                                end_date_in.set_value('')
                                reason_in.set_value('')
                                refresh_self_history()
                            else:
                                ui.notify('Failed to submit request', color='red')
                                
                        ui.button('Submit Request', on_click=submit_leave).classes('w-full bg-[#A352D5] text-white py-3 rounded-xl font-bold')

                    # History Tables
                    with ui.card().classes('flex-1 bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4'):
                        ui.label('My Activity History').classes('text-xl font-bold text-white mb-2')
                        
                        with ui.row().classes('w-full border-b border-slate-800 pb-2'):
                            ui.label('Leaves History').classes('text-sm font-bold text-purple-400')
                        leaves_history_list = ui.column().classes('w-full gap-2 max-h-[200px] overflow-y-auto mb-4')
                        
                        with ui.row().classes('w-full border-b border-slate-800 pb-2'):
                            ui.label('Recent Attendance').classes('text-sm font-bold text-green-400')
                        att_history_list = ui.column().classes('w-full gap-2 max-h-[200px] overflow-y-auto')

                        def refresh_self_history():
                            leaves_history_list.clear()
                            att_history_list.clear()
                            
                            leaves = api.get_leave_requests()
                            my_leaves = [l for l in leaves if l['employee_id'] == api.CURRENT_USER['id']]
                            
                            with leaves_history_list:
                                if not my_leaves:
                                    ui.label('No leave requests.').classes('text-gray-500 italic text-xs')
                                else:
                                    for l in my_leaves:
                                        with ui.row().classes('w-full justify-between items-center p-2 bg-slate-900/40 rounded border border-slate-800/40 text-xs'):
                                            ui.label(f"{l['leave_type']} ({l['start_date']} to {l['end_date']})").classes('font-bold text-white')
                                            
                                            status_color = 'bg-yellow-950/60 text-yellow-300 border border-yellow-500/30'
                                            if l['status'] == 'Approved':
                                                status_color = 'bg-green-950/60 text-green-300 border border-green-500/30'
                                            elif l['status'] == 'Rejected':
                                                status_color = 'bg-red-950/60 text-red-300 border border-red-500/30'
                                                
                                            ui.label(l['status']).classes(f'px-2 py-0.5 rounded font-bold {status_color}')

                            att = api.get_attendance()
                            # My attendance records
                            my_att = [a for a in att if a['employee_id'] == api.CURRENT_USER['id']]
                            with att_history_list:
                                if not my_att:
                                    ui.label('No attendance logged.').classes('text-gray-500 italic text-xs')
                                else:
                                    for a in my_att[:10]:
                                        with ui.row().classes('w-full justify-between items-center p-2 bg-slate-900/40 rounded border border-slate-800/40 text-xs'):
                                            ui.label(a['date']).classes('font-bold text-white')
                                            clock_in_time = a['clock_in'].split('T')[1][:5] if 'T' in a['clock_in'] else a['clock_in'][:5]
                                            clock_out_time = (a['clock_out'].split('T')[1][:5] if 'T' in a['clock_out'] else a['clock_out'][:5]) if a['clock_out'] else 'Punching...'
                                            ui.label(f"{clock_in_time} - {clock_out_time}").classes('text-gray-400')
                                            ui.label(f"{a['working_hours']} hrs").classes('text-green-300 font-mono font-bold')

                        refresh_self_history()

            # --- LEAVE APPROVALS TAB ---
            if can_approve:
                with ui.tab_panel(approvals_tab):
                    with ui.card().classes('w-full bg-[#18181C] p-6 border border-slate-800 rounded-2xl'):
                        ui.label('Pending Leave Approvals').classes('text-xl font-bold text-white mb-4')
                        
                        approvals_container = ui.column().classes('w-full gap-3')

                        def refresh_approvals():
                            approvals_container.clear()
                            leaves = api.get_leave_requests()
                            pending = [l for l in leaves if l['status'] == 'Pending']
                            
                            with approvals_container:
                                if not pending:
                                    ui.label('No pending leave requests to approve. Good job!').classes('text-gray-500 italic py-4')
                                else:
                                    for l in pending:
                                        emp_name = l.get('user', {}).get('full_name') or users_dict.get(l['employee_id'], f"Employee {l['employee_id']}")
                                        
                                        with ui.row().classes('w-full justify-between items-center p-4 bg-slate-900/40 rounded-xl border border-slate-800/60'):
                                            with ui.column().classes('gap-1'):
                                                ui.label(emp_name).classes('font-bold text-white text-sm')
                                                ui.label(f"Type: {l['leave_type']} | Dates: {l['start_date']} to {l['end_date']}").classes('text-xs text-gray-400')
                                                if l['reason']:
                                                    ui.label(f"Reason: {l['reason']}").classes('text-xs text-purple-300 italic max-w-lg')
                                                    
                                                approver_name = users_dict.get(l['approved_by'], f"User {l['approved_by']}") if l['approved_by'] else "None"
                                                ui.label(f"Status: {l['status']} | Approver: {approver_name}").classes('text-[10px] text-gray-500 mt-1')

                                            with ui.row().classes('gap-2'):
                                                # Reject
                                                def reject_req(leave_id=l['id']):
                                                    api.approve_leave_request(leave_id, approve=False)
                                                    ui.notify('Leave request rejected', color='red')
                                                    refresh_approvals()
                                                    refresh_self_history()
                                                ui.button('Reject', color='red', on_click=reject_req).classes('text-xs font-bold text-white px-3 py-1.5 rounded-lg')
                                                
                                                # Approve
                                                def approve_req(leave_id=l['id']):
                                                    api.approve_leave_request(leave_id, approve=True)
                                                    ui.notify('Leave request approved', color='green')
                                                    refresh_approvals()
                                                    refresh_self_history()
                                                ui.button('Approve', color='green', on_click=approve_req).classes('text-xs font-bold text-white px-3 py-1.5 rounded-lg')

                        refresh_approvals()

            # --- ATTENDANCE DIRECTORY TAB ---
            if can_view_directory:
                with ui.tab_panel(directory_tab):
                    with ui.card().classes('w-full bg-[#18181C] p-6 border border-slate-800 rounded-2xl'):
                        ui.label('Employee Attendance History').classes('text-xl font-bold text-white mb-4')
                        
                        directory_container = ui.column().classes('w-full gap-2 max-h-[500px] overflow-y-auto')

                        def refresh_att_directory():
                            directory_container.clear()
                            records = api.get_attendance()
                            
                            with directory_container:
                                if not records:
                                    ui.label('No attendance records logged.').classes('text-gray-500 italic')
                                else:
                                    for r in records:
                                        emp_name = users_dict.get(r['employee_id'], f"Employee {r['employee_id']}")
                                        clock_in_time = r['clock_in'].split('T')[1][:5] if 'T' in r['clock_in'] else r['clock_in'][:5]
                                        clock_out_time = (r['clock_out'].split('T')[1][:5] if 'T' in r['clock_out'] else r['clock_out'][:5]) if r['clock_out'] else 'Punching...'
                                        
                                        with ui.row().classes('w-full justify-between items-center p-3 bg-slate-900/30 rounded-xl border border-slate-800/40 text-xs'):
                                            with ui.column().classes('gap-0.5'):
                                                ui.label(emp_name).classes('font-bold text-white')
                                                ui.label(f"Date: {r['date']}").classes('text-[10px] text-gray-500')
                                            ui.label(f"Punches: {clock_in_time} - {clock_out_time}").classes('text-gray-400 font-medium')
                                            ui.label(f"Total: {r['working_hours']} hrs").classes('text-purple-300 font-mono font-bold')

                        ui.button('Refresh Directory', on_click=refresh_att_directory).classes('mb-4 bg-blue-600 text-white')
                        refresh_att_directory()

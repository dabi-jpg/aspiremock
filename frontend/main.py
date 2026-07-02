from nicegui import ui
from frontend.pages.login import login_page
from frontend.pages.admin import admin_dashboard
from frontend.pages.chat import chat_dashboard
from frontend.pages.projects import projects_dashboard
from frontend.pages.assignments import assignments_dashboard
from frontend.pages.hr_manager import hr_manager_dashboard
from frontend import api

# State for current tab
app_state = {'current_tab': 'Dashboard'}

login_page()

ASPIRE_LOGO_SVG = (
    '<svg width="32" height="32" viewBox="0 0 100 100" fill="none" '
    'xmlns="http://www.w3.org/2000/svg">'
    '<path d="M50 15 L85 75 L65 75 L50 45 L35 75 L15 75 Z" fill="#A352D5"/>'
    '<path d="M50 35 L70 70 L60 70 L50 52 L40 70 L30 70 Z" fill="#b56ae6" '
    'opacity="0.8"/>'
    '<path d="M50 55 L58 68 L42 68 Z" fill="#ffffff" opacity="0.9"/>'
    '</svg>'
)


@ui.page('/')
def index():
    ui.dark_mode().enable()
    if not api.CURRENT_USER:
        ui.navigate.to('/login')
        return

    if api.CURRENT_USER.get('must_change_password'):
        with ui.dialog() as pwd_dialog, ui.card().classes(
            'bg-slate-800 text-white p-6 border border-slate-700 w-96'
        ):
            ui.label('Mandatory Password Change').classes(
                'text-xl font-bold mb-4 text-red-400'
            )
            ui.label('Please set a new password to continue.').classes(
                'mb-4'
            )
            old_pwd = ui.input('Old Password', password=True).classes(
                'w-full mb-2'
            )
            new_pwd = ui.input('New Password', password=True).classes(
                'w-full mb-2'
            )
            conf_pwd = ui.input('Confirm Password', password=True).classes(
                'w-full mb-4'
            )
            error_lbl = ui.label('').classes('text-red-500 mb-2 hidden')

            def do_change():
                if new_pwd.value != conf_pwd.value:
                    error_lbl.set_text(
                        'Passwords do not match'
                    ).classes(remove='hidden')
                    return
                if api.change_password(old_pwd.value, new_pwd.value):
                    api.CURRENT_USER['must_change_password'] = False
                    pwd_dialog.close()
                    ui.notify('Password updated successfully', color='green')
                else:
                    error_lbl.set_text(
                        'Incorrect old password or error'
                    ).classes(remove='hidden')

            ui.button(
                'Change Password', on_click=do_change
            ).classes('w-full bg-blue-600 text-white')
        pwd_dialog.props('persistent')
        pwd_dialog.open()

    def logout():
        api.TOKEN = None
        api.CURRENT_USER = None
        ui.navigate.to('/login')

    with ui.row().classes('w-full h-screen m-0 p-0 no-wrap bg-[#121215]'):
        # Left Sidebar Navigation (Column 1)
        with ui.column().classes(
            'w-64 bg-[#0B0B0D] h-full p-4 border-r border-slate-800/60 '
            'shrink-0 flex flex-col justify-between'
        ):
            with ui.column().classes('w-full gap-4'):
                # Brand Header
                with ui.row().classes('items-center gap-3 mb-6 px-2'):
                    ui.html(ASPIRE_LOGO_SVG)
                    ui.label('Aspire Systems').classes(
                        'text-lg font-bold text-white tracking-wide'
                    )

                # Mock Search Bar
                with ui.row().classes(
                    'w-full bg-slate-800/30 rounded-xl p-2 items-center mb-4 '
                    'border border-slate-700/30'
                ):
                    ui.icon('search').classes('text-gray-500 ml-1 text-sm')
                    ui.input(placeholder='Search...').classes(
                        'bg-transparent text-white text-xs border-none '
                        'outline-none flex-1 -mt-2 -mb-2'
                    ).props('borderless dark dense')

                ui.label('FAVORITES').classes(
                    'text-[10px] font-bold text-gray-500 mb-2 px-2 '
                    'tracking-wider'
                )

                def set_tab(tab_name):
                    if app_state['current_tab'] == 'Chat' and tab_name != 'Chat':
                        if hasattr(chat_dashboard, 'timer') and chat_dashboard.timer:
                            try:
                                chat_dashboard.timer.cancel()
                            except Exception:
                                pass
                    app_state['current_tab'] = tab_name
                    main_content.refresh()
                    sidebar_content.refresh()

                @ui.refreshable
                def sidebar_content():
                    with ui.column().classes('w-full gap-1'):
                        menu_items = [
                            {
                                "name": "Dashboard",
                                "icon": "dashboard",
                                "key": "Dashboard"
                            },
                            {
                                "name": "Projects",
                                "icon": "work",
                                "key": "Projects"
                            },
                            {
                                "name": "Assignments",
                                "icon": "assignment",
                                "key": "Assignments"
                            },
                            {
                                "name": "Chat",
                                "icon": "chat",
                                "key": "Chat"
                            },
                            {
                                "name": "HR & Attendance",
                                "icon": "badge",
                                "key": "HR & Attendance"
                            }
                        ]
                        for item in menu_items:
                            is_active = (
                                app_state['current_tab'] == item['key']
                            )
                            bg_class = (
                                'bg-[#1E1B29] border-l-4 border-[#A352D5] '
                                'text-white'
                                if is_active else
                                'text-gray-400 hover:text-white '
                                'hover:bg-slate-800/20 border-l-4 '
                                'border-transparent'
                            )
                            with ui.row().classes(
                                f'w-full items-center p-2.5 rounded-r-xl '
                                f'cursor-pointer transition-all duration-200 '
                                f'{bg_class}'
                            ).on(
                                'click',
                                lambda item=item: set_tab(item['key'])
                            ):
                                ui.icon(item['icon']).classes('text-base')
                                ui.label(item['name']).classes(
                                    'font-bold text-sm tracking-wide ml-3'
                                )

                sidebar_content()

            with ui.column().classes('w-full gap-2 mt-auto'):
                ui.button(
                    '+ New Project', on_click=lambda: set_tab('Projects')
                ).classes(
                    'w-full py-2.5 bg-[#A352D5] hover:bg-[#b56ae6] text-white '
                    'font-bold rounded-xl shadow-lg shadow-purple-500/10 '
                    'transition-all duration-300'
                )
                with ui.row().classes(
                    'w-full items-center p-2.5 text-gray-500 '
                    'hover:text-red-400 cursor-pointer '
                    'transition-colors duration-200'
                ).on(
                    'click', logout
                ):
                    ui.icon('logout').classes('text-base')
                    ui.label('Logout').classes('font-bold text-sm ml-3')

        # Main Content Area (Column 2)
        with ui.column().classes(
            'flex-1 h-full bg-[#121215] overflow-hidden flex flex-col no-wrap'
        ):
            # Page Header Strip
            with ui.row().classes(
                'w-full justify-between items-center p-6 border-b '
                'border-slate-800/60 shrink-0'
            ):
                with ui.column().classes('gap-1'):
                    with ui.row().classes('items-center gap-2'):
                        ui.element('div').classes(
                            'w-3 h-3 bg-[#A352D5] rounded-sm'
                        )
                        ui.label('Aspire Workspace').classes(
                            'text-xl font-bold text-white'
                        )
                    with ui.row().classes(
                        'items-center gap-4 text-[11px] text-gray-500 '
                        'font-medium'
                    ):
                        ui.label('🌐 Website').classes(
                            'hover:text-white cursor-pointer'
                        )
                        ui.label('📱 iOS App').classes(
                            'hover:text-white cursor-pointer'
                        )
                        ui.label('🎨 Design Shot').classes(
                            'hover:text-white cursor-pointer'
                        )
                # Right options
                with ui.row().classes('items-center gap-4'):
                    ui.icon('search').classes(
                        'text-gray-400 hover:text-white cursor-pointer text-lg'
                    )
                    ui.icon('star_border').classes(
                        'text-gray-400 hover:text-[#A352D5] cursor-pointer '
                        'text-lg'
                    )
                    ui.icon('more_horiz').classes(
                        'text-gray-400 hover:text-white cursor-pointer text-lg'
                    )

            with ui.row().classes(
                'w-full gap-6 text-xs font-bold border-b border-slate-800/40 '
                'px-6 py-2 text-gray-500 uppercase tracking-wider shrink-0'
            ):
                ui.label('Discussion').classes(
                    'hover:text-white cursor-pointer'
                )
                ui.label('Tasks').classes(
                    'text-[#A352D5] border-b-2 border-[#A352D5] pb-2 '
                    'cursor-pointer'
                )
                ui.label('Timeline').classes(
                    'hover:text-white cursor-pointer'
                )
                ui.label('Files').classes(
                    'hover:text-white cursor-pointer'
                )
                ui.label('Overview').classes(
                    'hover:text-white cursor-pointer'
                )

            # Page container
            with ui.column().classes(
                'w-full flex-1 overflow-auto p-6 text-white'
            ):
                @ui.refreshable
                def main_content():
                    if app_state['current_tab'] == 'Dashboard':
                        role_name = api.CURRENT_USER.get('role', {}).get('role_name') or "Employee"
                        if api.CURRENT_USER.get('role_id') == 1 or role_name == 'IT Administrator':
                            admin_dashboard()
                        else:
                            with ui.column().classes('w-full gap-6'):
                                # Welcome banner
                                with ui.row().classes('w-full items-center justify-between bg-gradient-to-r from-purple-900 to-slate-900 p-6 rounded-2xl border border-slate-800'):
                                    with ui.column().classes('gap-1'):
                                        ui.label(f"Welcome back, {api.CURRENT_USER.get('full_name')}!").classes('text-3xl font-bold text-white')
                                        ui.label(f"Designation: {api.CURRENT_USER.get('designation') or 'N/A'} | Department: {api.CURRENT_USER.get('department', {}).get('department_name') or 'N/A'}").classes('text-sm text-purple-300')
                                    ui.label(api.CURRENT_USER.get('employee_id')).classes('bg-[#1E1B29] border border-purple-500/30 text-purple-300 text-lg font-mono px-4 py-1.5 rounded-xl font-bold')

                                # Statistics Row
                                stats = api.get_dashboard_stats()
                                with ui.row().classes('w-full gap-4 items-stretch'):
                                    # Card 1: Assignments
                                    with ui.card().classes('flex-1 bg-[#18181C] p-4 border border-slate-800 rounded-xl items-center gap-1'):
                                        ui.icon('assignment', size='md').classes('text-purple-400')
                                        ui.label('My Tasks').classes('text-xs text-gray-500 font-bold uppercase')
                                        ui.label(str(stats['assignments_count'])).classes('text-2xl font-bold text-white')
                                    
                                    # Card 2: Projects
                                    with ui.card().classes('flex-1 bg-[#18181C] p-4 border border-slate-800 rounded-xl items-center gap-1'):
                                        ui.icon('work', size='md').classes('text-blue-400')
                                        ui.label('Projects').classes('text-xs text-gray-500 font-bold uppercase')
                                        ui.label(str(stats['projects_count'])).classes('text-2xl font-bold text-white')

                                    # Card 3: Chat Rooms
                                    with ui.card().classes('flex-1 bg-[#18181C] p-4 border border-slate-800 rounded-xl items-center gap-1'):
                                        ui.icon('chat', size='md').classes('text-green-400')
                                        ui.label('Channels').classes('text-xs text-gray-500 font-bold uppercase')
                                        ui.label(str(stats['chats_count'])).classes('text-2xl font-bold text-white')

                                # Announcements list
                                with ui.card().classes('w-full bg-[#18181C] p-6 border border-slate-800 rounded-2xl gap-4'):
                                    ui.label('Recent Company Announcements').classes('text-lg font-bold text-white border-b border-slate-800 pb-2')
                                    anns = api.get_announcements()
                                    if not anns:
                                        ui.label('No Announcements').classes('text-gray-500 italic text-xs')
                                    else:
                                        for a in anns[:5]:
                                            with ui.column().classes('w-full bg-slate-900/40 p-3.5 rounded-xl border border-slate-850 gap-1.5'):
                                                with ui.row().classes('w-full justify-between items-center'):
                                                    ui.label(a['title']).classes('font-bold text-white text-sm')
                                                    prio_color = 'text-red-400 bg-red-950/40 border border-red-500/20' if a['priority'] == 'Emergency' else ('text-yellow-400 bg-yellow-950/40 border border-yellow-500/20' if a['priority'] == 'Important' else 'text-gray-400 bg-slate-800')
                                                    ui.label(a['priority']).classes(f'text-[8px] px-2 py-0.5 rounded font-bold uppercase {prio_color}')
                                                ui.label(a['content']).classes('text-xs text-gray-400 leading-relaxed')
                                                ui.label(f"Posted: {a['created_at'].split('T')[0] if 'T' in a['created_at'] else a['created_at']}").classes('text-[9px] text-gray-600')
                    elif app_state['current_tab'] == 'Chat':
                        chat_dashboard()
                    elif app_state['current_tab'] == 'Projects':
                        projects_dashboard()
                    elif app_state['current_tab'] == 'Assignments':
                        assignments_dashboard()
                    elif app_state['current_tab'] == 'HR & Attendance':
                        hr_manager_dashboard()
                    else:
                        ui.label(
                            f"{app_state['current_tab']} coming soon."
                        ).classes('text-xl text-gray-400 italic')

                main_content()

        # Right Sidebar Activity Pane (Column 3)
        names = api.CURRENT_USER['full_name'].split()
        initials = (
            "".join([n[0] for n in names[:2]]).upper()
            if names else "US"
        )

        with ui.column().classes(
            'w-80 bg-[#0B0B0D] h-full p-6 border-l border-slate-800/60 '
            'shrink-0 flex flex-col no-wrap justify-between'
        ):
            # Profile Card
            with ui.column().classes(
                'w-full items-center text-center gap-3 mb-6'
            ):
                with ui.element('div').classes('relative'):
                    ui.html(
                        f'<div class="w-20 h-20 rounded-full border-2 '
                        f'border-[#A352D5] flex items-center justify-center '
                        f'bg-gradient-to-tr from-purple-950 to-slate-900 '
                        f'overflow-hidden shadow-lg '
                        f'shadow-purple-500/25">'
                        f'<span class="text-white text-2xl font-bold">'
                        f'{initials}</span></div>'
                    )
                    ui.element('div').classes(
                        'absolute bottom-0 right-0 w-4 h-4 bg-green-500 '
                        'rounded-full border-2 border-[#0B0B0D]'
                    )

                with ui.column().classes('gap-0.5 items-center'):
                    ui.label(api.CURRENT_USER['full_name']).classes(
                        'text-lg font-bold text-white'
                    )
                    ui.label(
                        '@' + api.CURRENT_USER['full_name'].lower().replace(
                            ' ', '.'
                        )
                    ).classes('text-xs text-gray-500')

                role_name = (
                    api.CURRENT_USER.get('role', {}).get('role_name') or 'Team Member'
                    if api.CURRENT_USER.get('role') else 'Team Member'
                )
                with ui.row().classes('gap-2 mt-1'):
                    ui.label(role_name).classes(
                        'bg-purple-950/60 border border-purple-500/30 '
                        'text-purple-300 text-[9px] px-2 py-0.5 rounded-full '
                        'font-bold uppercase tracking-wider'
                    )
                    ui.label('Cloud Spec').classes(
                        'bg-slate-800 border border-slate-700 text-gray-300 '
                        'text-[9px] px-2 py-0.5 rounded-full font-bold '
                        'uppercase tracking-wider'
                    )

            ui.button(
                'Open Full Chat', on_click=lambda: set_tab('Chat')
            ).classes(
                'w-full py-2.5 bg-[#A352D5] hover:bg-[#b56ae6] text-white '
                'font-bold rounded-xl shadow-lg shadow-purple-500/10 '
                'transition-all duration-300 mb-6'
            )

            # Activity Feed
            ui.label('Recent Activity').classes(
                'text-[10px] font-bold text-gray-500 uppercase tracking-wider '
                'mb-4'
            )
            with ui.column().classes(
                'w-full gap-4 flex-1 overflow-y-auto pr-1'
            ):
                activities = api.get_audit_logs()
                if not activities:
                    ui.label('No Activities Found').classes('text-xs text-gray-500 italic m-auto')
                else:
                    users_list = api.get_users()
                    users_map = {u['id']: u['full_name'] for u in users_list}
                    for act in activities[:10]:
                        actor_name = users_map.get(act['performed_by'], f"User {act['performed_by']}")
                        act_init = "".join([n[0] for n in actor_name.split()[:2]]).upper()
                        time_str = act['created_at'].split('T')[1][:5] if 'T' in act['created_at'] else act['created_at']
                        with ui.row().classes(
                            'w-full no-wrap gap-3 items-start bg-slate-900/40 '
                            'p-2.5 rounded-xl border border-slate-800/40 '
                            'hover:bg-slate-800/20 transition-all duration-200'
                        ):
                            ui.html(
                                f'<div class="w-8 h-8 rounded-full border '
                                f'border-slate-700 flex items-center '
                                f'justify-center bg-slate-800 text-[10px] '
                                f'font-bold text-purple-300 shrink-0">'
                                f'{act_init}</div>'
                            )
                            with ui.column().classes('gap-0.5 flex-1 min-w-0'):
                                with ui.row().classes(
                                    'w-full justify-between items-baseline'
                                ):
                                    ui.label(actor_name).classes(
                                        'text-xs font-bold text-white truncate '
                                        'max-w-[120px]'
                                    )
                                    ui.label(time_str).classes(
                                        'text-[9px] text-gray-500 shrink-0'
                                    )
                                ui.label(act['action']).classes(
                                    'text-[11px] text-gray-400 leading-normal '
                                    'line-clamp-2'
                                )


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title='TMS Enterprise', port=8080, dark=True)

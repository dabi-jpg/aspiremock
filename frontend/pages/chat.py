from nicegui import ui
from frontend import api

def chat_dashboard():
    # Local state for chat dashboard
    state = {
        'selected_room_id': None,
        'selected_direct_user_id': None,
        'selected_title': "Select a chat room to begin secure communications",
        'messages': []
    }

    # Fetch users mapping for showing sender names
    users = api.get_users()
    user_names = {u['id']: u['full_name'] for u in users}

    with ui.row().classes('w-full h-[650px] gap-4 no-wrap text-white bg-[#121215] rounded-2xl border border-slate-800/40 p-4'):
        # Sidebar: Rooms & Direct Messages
        with ui.column().classes('w-72 h-full bg-[#0B0B0D] p-4 rounded-xl border border-slate-850 flex flex-col justify-between shrink-0'):
            with ui.column().classes('w-full gap-4 overflow-y-auto flex-1 pr-1'):
                # 1. Group Channels
                ui.label('GROUP ROOMS').classes('text-[10px] font-bold text-gray-500 tracking-wider mb-2')
                rooms_container = ui.column().classes('w-full gap-1')

                def refresh_rooms_list():
                    rooms_container.clear()
                    rooms = api.get_chat_rooms()
                    with rooms_container:
                        if not rooms:
                            ui.label('No groups joined.').classes('text-xs text-gray-500 italic px-2')
                        else:
                            for r in rooms:
                                is_active = state['selected_room_id'] == r['id']
                                color_cls = 'bg-purple-950/60 border-l-2 border-[#A352D5] text-white' if is_active else 'text-gray-400 hover:bg-slate-800/20 hover:text-white'
                                icon_type = 'lan' if r['chat_type'] == 'Department' else ('groups' if r['chat_type'] == 'Team' else 'work')
                                
                                with ui.row().classes(f'w-full items-center p-2 rounded-r-lg cursor-pointer transition-all duration-200 {color_cls}').on('click', lambda r=r: select_room(r)):
                                    ui.icon(icon_type, size='xs')
                                    ui.label(r['chat_name'] or f"Chat Room {r['id']}").classes('text-xs font-bold truncate flex-1 ml-2')

                refresh_rooms_list()

                # 2. Direct Messages
                ui.label('DIRECT MESSAGES').classes('text-[10px] font-bold text-gray-500 tracking-wider mt-4 mb-2')
                dms_container = ui.column().classes('w-full gap-1')

                def refresh_dms_list():
                    dms_container.clear()
                    with dms_container:
                        for u in users:
                            if u['id'] != api.CURRENT_USER['id']:
                                is_active = state['selected_direct_user_id'] == u['id']
                                color_cls = 'bg-purple-950/60 border-l-2 border-[#A352D5] text-white' if is_active else 'text-gray-400 hover:bg-slate-800/20 hover:text-white'
                                
                                with ui.row().classes(f'w-full items-center p-2 rounded-r-lg cursor-pointer transition-all duration-200 {color_cls}').on('click', lambda u=u: select_direct_user(u)):
                                    ui.icon('person', size='xs')
                                    ui.label(u['full_name']).classes('text-xs font-bold truncate flex-1 ml-2')

                refresh_dms_list()

            ui.button('Create Room', icon='add', on_click=lambda: show_create_room()).classes('w-full bg-[#A352D5] text-white rounded-xl text-xs py-2 mt-4')

        # Main Chat Pane
        with ui.column().classes('flex-1 h-full bg-[#0B0B0D] p-4 rounded-xl border border-slate-850 justify-between no-wrap'):
            # Header
            with ui.row().classes('w-full justify-between items-center pb-3 border-b border-slate-800 shrink-0'):
                with ui.row().classes('items-center gap-2'):
                    ui.icon('lock', size='xs').classes('text-[#A352D5]')
                    title_label = ui.label(state['selected_title']).classes('text-sm font-bold text-white')
                ui.label('Fernet Encrypted').classes('text-[9px] bg-slate-900 border border-slate-800 text-gray-500 px-2 py-0.5 rounded')

            # Chat history area
            chat_scroller = ui.column().classes('w-full flex-1 overflow-y-auto py-4 pr-2 gap-4 no-wrap')
            
            # Input Area
            with ui.row().classes('w-full items-center gap-2 pt-3 border-t border-slate-800 shrink-0'):
                msg_input = ui.input(placeholder='Type a secure message...').classes('flex-1 bg-slate-900 border-none outline-none text-white px-4 py-1.5 rounded-xl text-sm')
                
                def send_msg():
                    if not msg_input.value:
                        return
                    content = msg_input.value
                    msg_input.set_value('')
                    
                    if state['selected_room_id']:
                        api.send_room_message(state['selected_room_id'], content)
                    elif state['selected_direct_user_id']:
                        api.send_direct_message(state['selected_direct_user_id'], content)
                    else:
                        ui.notify('Select a chat to send messages', color='warning')
                        return
                        
                    refresh_messages()

                ui.button(icon='send', on_click=send_msg).classes('bg-[#A352D5] hover:bg-[#b56ae6] text-white p-3 rounded-xl min-w-0 shadow-lg shadow-purple-500/10')

    # Selecting group chat room
    def select_room(room):
        state['selected_room_id'] = room['id']
        state['selected_direct_user_id'] = None
        state['selected_title'] = room['chat_name'] or f"Chat Room {room['id']}"
        title_label.set_text(state['selected_title'])
        refresh_rooms_list()
        refresh_dms_list()
        refresh_messages()

    # Selecting direct chat user
    def select_direct_user(u):
        state['selected_room_id'] = None
        state['selected_direct_user_id'] = u['id']
        state['selected_title'] = f"Direct Chat: {u['full_name']}"
        title_label.set_text(state['selected_title'])
        refresh_rooms_list()
        refresh_dms_list()
        refresh_messages()

    # Create group room dialog
    def show_create_room():
        with ui.dialog() as dialog, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl w-96 gap-4'):
            ui.label('Create New Chat Room').classes('text-lg font-bold text-white')
            name_in = ui.input('Room Name').classes('w-full').props('outlined dark label-color=purple color=purple')
            type_in = ui.select(['Team', 'Project', 'Department'], label='Room Type', value='Team').classes('w-full').props('outlined dark label-color=purple color=purple')
            
            def do_create():
                if name_in.value:
                    res = api.create_chat_room(name_in.value, type_in.value)
                    if res:
                        ui.notify('Room created successfully', color='green')
                        refresh_rooms_list()
                        dialog.close()
                    else:
                        ui.notify('Failed to create room', color='red')
            
            ui.button('Create', on_click=do_create).classes('w-full bg-[#A352D5] text-white py-2 rounded-xl')
        dialog.open()

    # Refresh messages logic
    async def refresh_messages():
        from nicegui import run
        if state['selected_room_id']:
            messages = await run.io_bound(api.get_room_messages, state['selected_room_id'])
        elif state['selected_direct_user_id']:
            messages = await run.io_bound(api.get_direct_messages, state['selected_direct_user_id'])
        else:
            if state['messages']:
                chat_scroller.clear()
                with chat_scroller:
                    ui.label('Select a chat room or employee to view chat history').classes('text-gray-500 italic m-auto text-xs')
                state['messages'] = []
            return

        # Compare message signatures to avoid unnecessary DOM refreshes
        sig_new = [(m['id'], m['content'], m.get('created_at')) for m in messages]
        sig_old = [(m['id'], m['content'], m.get('created_at')) for m in state['messages']]
        
        if sig_new == sig_old:
            return

        state['messages'] = messages
        chat_scroller.clear()
        with chat_scroller:
            if not messages:
                ui.label('No messages yet. Say hello!').classes('text-gray-500 italic m-auto text-xs')
            else:
                for m in messages:
                    is_sent_by_me = m['sender_id'] == api.CURRENT_USER['id']
                    sender_name = "Me" if is_sent_by_me else (user_names.get(m['sender_id']) or f"User {m['sender_id']}")
                    
                    # Convert timestamp
                    time_str = m.get('created_at') or ""
                    if 'T' in time_str:
                        time_str = time_str.split('T')[1][:5]
                    elif ' ' in time_str:
                        time_str = time_str.split(' ')[1][:5]
                    else:
                        time_str = time_str[:5]
                        
                    ui.chat_message(
                        text=m['content'],
                        name=sender_name,
                        stamp=time_str,
                        sent=is_sent_by_me,
                        text_html=False
                    ).classes('w-full max-w-[80%] text-xs')
        # Autoscroll to bottom
        chat_scroller.run_method('scrollTo', 0, 100000)

    # Before creating, check if we already have a running timer, and cancel it
    if hasattr(chat_dashboard, 'timer') and chat_dashboard.timer:
        try:
            chat_dashboard.timer.cancel()
        except Exception:
            pass

    # Poll every 2 seconds for new messages
    timer = ui.timer(2.0, refresh_messages)
    chat_dashboard.timer = timer  # save ref to stop if needed


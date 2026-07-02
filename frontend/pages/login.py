from nicegui import ui
from frontend import api

def login_page():
    @ui.page('/login')
    def page():
        ui.dark_mode().enable()
        with ui.row().classes('w-full h-screen m-0 p-0 no-wrap bg-[#121215]'):
            # Left Panel: Brand Identity & Graphic
            with ui.column().classes(
                'w-1/2 h-full justify-center items-center bg-[#0A0A0C] '
                'relative p-12 overflow-hidden border-r border-slate-800'
            ):
                # SVG Wave Gradient Background
                ui.html('''
                <div class="absolute inset-0 opacity-20 pointer-events-none">
                    <svg class="w-full h-full" viewBox="0 0 100 100"
                         preserveAspectRatio="none">
                        <path d="M0,30 C30,60 60,20 100,40 L100,100 L0,100 Z"
                              fill="url(#purple-grad)"></path>
                        <defs>
                            <linearGradient id="purple-grad" x1="0%" y1="0%"
                                            x2="100%" y2="100%">
                                <stop offset="0%" stop-color="#A352D5" />
                                <stop offset="100%" stop-color="#000000" />
                            </linearGradient>
                        </defs>
                    </svg>
                </div>
                ''').classes('absolute inset-0')

                # Brand Logo & Title
                ui.html('''
                <div class="flex flex-col items-center gap-4 z-10 text-center">
                    <svg width="90" height="90" viewBox="0 0 100 100"
                         fill="none" xmlns="http://www.w3.org/2000/svg"
                         class="mb-4">
                        <path d="M50 15 L85 75 L65 75 L50 45 L35 75 L15 75 Z"
                              fill="#A352D5" />
                        <path d="M50 35 L70 70 L60 70 L50 52 L40 70 L30 70 Z"
                              fill="#b56ae6" opacity="0.8" />
                        <path d="M50 55 L58 68 L42 68 Z"
                              fill="#ffffff" opacity="0.9" />
                    </svg>
                    <h1 class="text-white text-4xl font-extrabold
                               tracking-wider">Aspire Systems</h1>
                    <p class="text-gray-400 text-sm max-w-sm mt-2">
                        Enterprise Team & Project Management Workspace
                    </p>
                </div>
                ''')

            # Right Panel: Login Credentials Form
            with ui.column().classes(
                'w-1/2 h-full justify-center items-center bg-[#1E1E22] p-12'
            ):
                with ui.column().classes('w-full max-w-[400px] gap-6'):
                    ui.label('Welcome back').classes(
                        'text-4xl font-bold text-white mb-2'
                    )

                    emp_id = ui.input('Employee ID').classes(
                        'w-full text-white'
                    ).props('outlined dark label-color=purple color=purple')

                    password = ui.input(
                        'Password', password=True, password_toggle_button=True
                    ).classes('w-full text-white').props(
                        'outlined dark label-color=purple color=purple'
                    )

                    error_msg = ui.label('').classes(
                        'text-red-500 text-sm hidden'
                    )

                    def show_forgot_password():
                        with ui.dialog() as dialog, ui.card().classes('bg-[#121215] text-white border border-slate-800 p-6 rounded-2xl w-80 gap-4'):
                            ui.label('Forgot Password').classes('text-xl font-bold text-white')
                            ui.label('Please contact your IT Administrator.').classes('text-sm text-gray-300')
                            ui.button('OK', on_click=dialog.close).classes('bg-[#A352D5] text-white w-full py-2 rounded-xl')
                        dialog.open()

                    with ui.row().classes('w-full justify-end -mt-2'):
                        ui.label('Forgot Password?').classes(
                            'text-[#A352D5] hover:text-[#b56ae6] text-sm '
                            'font-semibold cursor-pointer transition-colors duration-200'
                        ).on('click', show_forgot_password)

                    def try_login():
                        if api.login(emp_id.value, password.value):
                            ui.navigate.to('/')
                        else:
                            error_msg.set_text(
                                'Invalid credentials or inactive account'
                            )
                            error_msg.classes(remove='hidden')

                    ui.button('Sign In', on_click=try_login).classes(
                        'w-full py-4 bg-[#A352D5] hover:bg-[#b56ae6] '
                        'text-white font-bold text-lg rounded-xl shadow-lg '
                        'hover:shadow-purple-500/20 transition-all '
                        'duration-300'
                    )

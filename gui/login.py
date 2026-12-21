import customtkinter as ctk
from controllers.user_controller import UserController, ActiveUserManager
from utils.theme_manager import ThemeManager
from utils.state_manager import StateManager

class LoginScreen(ctk.CTkFrame):
    def __init__(self, parent, on_login_success):
        super().__init__(parent, fg_color=ThemeManager.BG_DARK)
        self.on_login_success = on_login_success
        self.state = StateManager()
        self.setup_ui()

    def setup_ui(self):
        # Center Container
        self.center_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.center_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Logo/Branding
        ctk.CTkLabel(self.center_frame, text="GYM PRO", font=("Helvetica", 48, "bold"), text_color=ThemeManager.ACCENT_BLUE).pack(pady=(0, 10))
        ctk.CTkLabel(self.center_frame, text="Elevate Your Progress", font=ThemeManager.FONT_BODY, text_color=ThemeManager.TEXT_SECONDARY).pack(pady=(0, 50))

        # User Selection Title
        ctk.CTkLabel(self.center_frame, text="Select Your Profile", font=ThemeManager.FONT_H2).pack(pady=10)

        # Users Container
        self.users_frame = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        self.users_frame.pack(pady=20)

        self.load_user_profiles()

        # Add User Button
        ctk.CTkButton(self.center_frame, text="+ Create New Profile", font=ThemeManager.FONT_BODY,
                      fg_color="transparent", border_width=1, border_color=ThemeManager.ACCENT_BLUE,
                      text_color=ThemeManager.ACCENT_BLUE, height=45, width=200,
                      command=self.show_create_user).pack(pady=20)

    def load_user_profiles(self):
        for widget in self.users_frame.winfo_children():
            widget.destroy()

        users = UserController.get_users()
        if not users:
            ctk.CTkLabel(self.users_frame, text="No profiles found. Create one to get started.", 
                         font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack()
            return

        # Grid for user cards
        for i, username in enumerate(users):
            btn = ctk.CTkButton(self.users_frame, text=f"👤 {username}", font=ThemeManager.FONT_BODY,
                                fg_color=ThemeManager.BG_CARD, hover_color="#3d3d3d",
                                height=60, width=180, corner_radius=10,
                                command=lambda name=username: self.login_as(name))
            btn.grid(row=i//2, column=i%2, padx=10, pady=10)

    def login_as(self, username):
        self.state.set_user(username)
        self.on_login_success()

    def show_create_user(self):
        # Simple dialog for now
        dialog = ctk.CTkInputDialog(text="Enter Your Name:", title="New Profile")
        name = dialog.get_input()
        if name:
            UserController.create_user(name)
            self.load_user_profiles()
            self.login_as(name)

import customtkinter as ctk
from gui.dashboard import Dashboard
from gui.user_profile import UserProfile
from gui.workout_logger import WorkoutLogger
from gui.analytics import Analytics
from gui.template_manager import TemplateManager
from gui.settings import Settings
from gui.login import LoginScreen
from controllers.template_controller import TemplateController
from utils.logger import setup_logging
from utils.theme_manager import ThemeManager
from utils.state_manager import StateManager

# Initialize Logging
setup_logging()

# Apply Global Theme
ThemeManager.apply_theme()

class GymTrackerApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.state = StateManager()
        
        # Seed templates if needed
        TemplateController.seed_predefined_templates()

        self.title("Gym Progress Tracker Pro")
        self.geometry("1280x800")
        self.minsize(1100, 750)
        self.configure(fg_color=ThemeManager.BG_DARK)

        # Main Container for switching between Login and App
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        if not self.state.current_user:
            self.show_login()
        else:
            self.show_main_app()

    def show_login(self):
        self.clear_container()
        self.login_screen = LoginScreen(self.container, on_login_success=self.show_main_app)
        self.login_screen.pack(fill="both", expand=True)

    def show_main_app(self):
        self.clear_container()
        
        # Sidebar Frame
        self.sidebar = ctk.CTkFrame(self.container, width=240, corner_radius=0, fg_color="#111111")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="GYM PRO", font=ThemeManager.FONT_H1, text_color=ThemeManager.ACCENT_BLUE)
        self.logo_label.pack(pady=(40, 40), padx=20)

        # Navigation Frame
        self.nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.nav_frame.pack(fill="both", expand=True)

        # Main Content Frame
        self.main_frame = ctk.CTkFrame(self.container, corner_radius=20, fg_color="transparent")
        self.main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Sidebar Buttons
        self.nav_buttons = {}
        self.create_nav_item("Dashboard", lambda: self.load_view(Dashboard, "dashboard_btn"), "dashboard_btn")
        self.create_nav_item("Workout Logger", lambda: self.load_view(WorkoutLogger, "workout_btn"), "workout_btn")
        self.create_nav_item("Templates", lambda: self.load_view(TemplateManager, "templates_btn"), "templates_btn")
        self.create_nav_item("Analytics", lambda: self.load_view(Analytics, "analytics_btn"), "analytics_btn")
        self.create_nav_item("User Profile", lambda: self.load_view(UserProfile, "user_btn"), "user_btn")
        self.create_nav_item("Settings", lambda: self.load_view(Settings, "settings_btn"), "settings_btn")

        # User Status & Logout
        self.user_info_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.user_info_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        
        self.user_label = ctk.CTkLabel(self.user_info_frame, text=f"👤 {self.state.get_user_name()}", 
                                      font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY)
        self.user_label.pack(side="left")
        
        self.logout_btn = ctk.CTkButton(self.user_info_frame, text="Logout", width=60, height=25,
                                        fg_color="transparent", text_color="#e74c3c", hover_color="#321e1e",
                                        command=self.handle_logout)
        self.logout_btn.pack(side="right")

        self.load_view(Dashboard, "dashboard_btn")

    def load_view(self, view_class, button_key):
        """Standardized view loading with a quick transition effect."""
        self.select_button(button_key)
        
        # Simple transition: hide, clear, rebuild
        for widget in self.main_frame.winfo_children():
            widget.destroy()
            
        view = view_class(self.main_frame)
        view.pack(fill="both", expand=True)
        
        # Refresh shared state info
        self.state = StateManager()
        if hasattr(self, 'user_label'):
            self.user_label.configure(text=f"👤 {self.state.get_user_name()}")

    def handle_logout(self):
        self.state.set_user("")
        self.show_login()

    def create_nav_item(self, text, command, key):
        btn = ctk.CTkButton(
            self.nav_frame,
            text=text,
            height=45,
            corner_radius=12,
            fg_color="transparent",
            text_color=ThemeManager.TEXT_SECONDARY,
            hover_color="#222222",
            anchor="w",
            font=ThemeManager.FONT_BODY,
            command=command
        )
        btn.pack(pady=4, padx=15, fill="x")
        self.nav_buttons[key] = btn

    def select_button(self, active_key):
        for key, btn in self.nav_buttons.items():
            if key == active_key:
                btn.configure(fg_color=ThemeManager.ACCENT_BLUE, text_color="white", hover_color=ThemeManager.ACCENT_BLUE)
            else:
                btn.configure(fg_color="transparent", text_color=ThemeManager.TEXT_SECONDARY, hover_color="#222222")

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    app = GymTrackerApp()
    app.mainloop()

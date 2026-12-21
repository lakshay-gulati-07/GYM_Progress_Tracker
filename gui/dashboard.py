import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta
from controllers.user_controller import UserController, ActiveUserManager
from controllers.workout_controller import WorkoutController
from controllers.analytics_controller import AnalyticsController
from utils.bmi_calculator import BMICalculator
from utils.theme_manager import ThemeManager
from utils.state_manager import StateManager
from gui.components.cards import StatCard

class Dashboard(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.state = StateManager()
        self.user = self.state.current_user
        self.setup_ui()

    def setup_ui(self):
        # Top Header Area
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 30))

        welcome_text = f"Welcome Back, {self.user.name if self.user else 'Guest'}!"
        ctk.CTkLabel(header_frame, text=welcome_text, font=ThemeManager.FONT_H1, text_color=ThemeManager.TEXT_PRIMARY).pack(side="left")

        # Action Buttons in Header
        action_bar = ctk.CTkFrame(header_frame, fg_color="transparent")
        action_bar.pack(side="right")

        ctk.CTkButton(action_bar, text="+ Log Workout", font=ThemeManager.FONT_BODY, 
                      fg_color=ThemeManager.ACCENT_BLUE, hover_color="#2980b9", height=40,
                      command=self.go_to_workout).pack(side="left", padx=10)

        # Main Scrollable Content
        self.content_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.content_scroll.pack(fill="both", expand=True)

        if not self.user:
            self.show_empty_state()
            return

        # KPI Row
        self.create_kpi_row()

        # Heatmap Section
        self.create_heatmap_section()

        # Activity & Quick Stats Row
        self.create_activity_section()

    def create_kpi_row(self):
        kpi_frame = ctk.CTkFrame(self.content_scroll, fg_color="transparent")
        kpi_frame.pack(fill="x", pady=10)
        kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        workouts = WorkoutController.get_user_workouts()
        total_workouts = len(workouts)
        last_session = workouts[-1].timestamp.split(" ")[0] if workouts else "N/A"
        
        # Get actual performance trends
        trends = AnalyticsController.get_performance_trends()
        streak = AnalyticsController.get_current_streak()

        StatCard(kpi_frame, "TOTAL WORKOUTS", str(total_workouts), trend=trends["freq_trend"], accent_color=ThemeManager.ACCENT_BLUE).grid(row=0, column=0, padx=10, sticky="nsew")
        StatCard(kpi_frame, "CURRENT STREAK", f"{streak} Days", trend="🔥" if streak > 0 else None, accent_color=ThemeManager.ACCENT_ORANGE).grid(row=0, column=1, padx=10, sticky="nsew")
        StatCard(kpi_frame, "LAST SESSION", last_session, accent_color=ThemeManager.ACCENT_GREEN).grid(row=0, column=2, padx=10, sticky="nsew")
        
        if self.user.height and self.user.weight_history:
            bmi = BMICalculator.calculate_bmi(self.user.weight_history[-1]["weight"], self.user.height)
            StatCard(kpi_frame, "VOLUME TREND", trends["volume_trend"] or "0%", trend=trends["volume_trend"], accent_color=ThemeManager.ACCENT_PURPLE).grid(row=0, column=3, padx=10, sticky="nsew")
        else:
            StatCard(kpi_frame, "WEEKLY VOLUME", trends["volume_trend"] or "0%", trend=trends["volume_trend"], accent_color=ThemeManager.ACCENT_PURPLE).grid(row=0, column=3, padx=10, sticky="nsew")

    def create_heatmap_section(self):
        heatmap_card = ctk.CTkFrame(self.content_scroll, **ThemeManager.get_card_settings())
        heatmap_card.pack(fill="x", pady=10, padx=10)
        
        ctk.CTkLabel(heatmap_card, text="Training Consistency (Last 12 Weeks)", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")
        
        # Prepare Data for Heatmap
        freq_data = AnalyticsController.get_workout_frequency_data()
        
        # Create a 7x12 matrix for the last 12 weeks
        matrix = np.zeros((7, 12))
        end_date = datetime.now().date()
        start_date = end_date - timedelta(weeks=12)
        
        # Fill matrix
        current = start_date
        while current <= end_date:
            col = (current - start_date).days // 7
            row = current.weekday()
            if col < 12:
                matrix[row, col] = freq_data.get(current, 0)
            current += timedelta(days=1)

        # Plot Heatmap
        fig, ax = plt.subplots(figsize=(10, 2.5))
        fig.patch.set_facecolor(ThemeManager.BG_CARD)
        ax.set_facecolor(ThemeManager.BG_CARD)
        
        im = ax.imshow(matrix, cmap="Blues", aspect="auto")
        
        # Styling
        ax.set_xticks(np.arange(12))
        ax.set_xticklabels([f"W{i+1}" for i in range(12)], color=ThemeManager.TEXT_SECONDARY, fontsize=8)
        ax.set_yticks(np.arange(7))
        ax.set_yticklabels(["M", "T", "W", "T", "F", "S", "S"], color=ThemeManager.TEXT_SECONDARY, fontsize=8)
        
        ax.tick_params(colors=ThemeManager.TEXT_SECONDARY, size=0)
        for spine in ax.spines.values():
            spine.set_visible(False)
            
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, heatmap_card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def create_activity_section(self):
        section_frame = ctk.CTkFrame(self.content_scroll, fg_color="transparent")
        section_frame.pack(fill="both", expand=True, pady=10)
        section_frame.grid_columnconfigure(0, weight=2)
        section_frame.grid_columnconfigure(1, weight=1)

        # Recent Workouts Card
        recent_card = ctk.CTkFrame(section_frame, **ThemeManager.get_card_settings())
        recent_card.grid(row=0, column=0, padx=10, sticky="nsew")
        
        ctk.CTkLabel(recent_card, text="Recent Activity", font=ThemeManager.FONT_H2, text_color=ThemeManager.TEXT_PRIMARY).pack(pady=20, padx=25, anchor="w")
        
        workouts = WorkoutController.get_user_workouts()
        if not workouts:
            ctk.CTkLabel(recent_card, text="No workouts logged yet.", font=ThemeManager.FONT_BODY, text_color=ThemeManager.TEXT_SECONDARY).pack(pady=40)
        else:
            for w in workouts[-5:][::-1]:
                item = ctk.CTkFrame(recent_card, fg_color="transparent")
                item.pack(fill="x", padx=25, pady=5)
                ctk.CTkLabel(item, text=f"🏋️ {w.name}", font=ThemeManager.FONT_BODY).pack(side="left")
                ctk.CTkLabel(item, text=w.timestamp.split(" ")[0], font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="right")
                ctk.CTkFrame(recent_card, height=1, fg_color="#3d3d3d").pack(fill="x", padx=25, pady=5)

        # Quick Stats/Tools Card
        tools_card = ctk.CTkFrame(section_frame, **ThemeManager.get_card_settings())
        tools_card.grid(row=0, column=1, padx=10, sticky="nsew")
        
        ctk.CTkLabel(tools_card, text="Quick Tools", font=ThemeManager.FONT_H2, text_color=ThemeManager.TEXT_PRIMARY).pack(pady=20, padx=25, anchor="w")
        
        buttons = [
            ("View Analytics", self.go_to_analytics, ThemeManager.ACCENT_BLUE),
            ("Manage Templates", self.go_to_templates, "#444444"),
            ("Export Reports", self.go_to_settings, "#444444")
        ]
        
        for text, cmd, color in buttons:
            ctk.CTkButton(tools_card, text=text, command=cmd, fg_color=color, height=45, font=ThemeManager.FONT_BODY).pack(pady=10, padx=25, fill="x")

    def show_empty_state(self):
        empty_frame = ctk.CTkFrame(self.content_scroll, fg_color="transparent")
        empty_frame.pack(expand=True, pady=100)
        
        ctk.CTkLabel(empty_frame, text="No Active User", font=ThemeManager.FONT_H2).pack()
        ctk.CTkLabel(empty_frame, text="Please select a profile to start tracking.", font=ThemeManager.FONT_BODY, text_color=ThemeManager.TEXT_SECONDARY).pack(pady=10)
        ctk.CTkButton(empty_frame, text="Set Up Profile", command=self.go_to_user_profile, fg_color=ThemeManager.ACCENT_BLUE).pack(pady=20)

    def go_to_workout(self):
        self.master.master.load_view(WorkoutLogger, "workout_btn")

    def go_to_analytics(self):
        self.master.master.load_view(Analytics, "analytics_btn")

    def go_to_templates(self):
        self.master.master.load_view(TemplateManager, "templates_btn")

    def go_to_user_profile(self):
        self.master.master.load_view(UserProfile, "user_btn")

    def go_to_settings(self):
        self.master.master.load_view(Settings, "settings_btn")

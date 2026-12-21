import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import seaborn as sns
from controllers.analytics_controller import AnalyticsController
from utils.theme_manager import ThemeManager
from utils.state_manager import StateManager
import pandas as pd
import numpy as np

class Analytics(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.state = StateManager()
        self.user = self.state.current_user
        
        if not self.user:
            self.show_empty_state()
            return

        self.setup_ui()

    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 20))
        ctk.CTkLabel(header_frame, text="Performance Analytics", font=ThemeManager.FONT_H1, text_color=ThemeManager.TEXT_PRIMARY).pack(side="left")

        # Filters Card
        filter_card = ctk.CTkFrame(self, **ThemeManager.get_card_settings())
        filter_card.pack(fill="x", padx=10, pady=10)
        
        # Grid for filters
        filter_card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(filter_card, text="Exercise:", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).grid(row=0, column=0, padx=20, pady=(15, 0), sticky="w")
        self.exercises = AnalyticsController.get_all_exercises()
        self.exercise_dropdown = ctk.CTkOptionMenu(filter_card, values=self.exercises or ["No Data"], 
                                                 fg_color="#1a1a1a", button_color="#333333",
                                                 font=ThemeManager.FONT_BODY, command=self.update_charts)
        self.exercise_dropdown.grid(row=1, column=0, padx=20, pady=(5, 15), sticky="ew")

        ctk.CTkLabel(filter_card, text="Primary Metric:", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).grid(row=0, column=1, padx=20, pady=(15, 0), sticky="w")
        self.metric_dropdown = ctk.CTkOptionMenu(filter_card, values=["Max Weight", "Estimated 1RM", "Total Volume"],
                                               fg_color="#1a1a1a", button_color="#333333",
                                               font=ThemeManager.FONT_BODY, command=self.update_charts)
        self.metric_dropdown.grid(row=1, column=1, padx=20, pady=(5, 15), sticky="ew")

        # Charts Area
        self.chart_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.chart_container.pack(fill="both", expand=True, padx=5, pady=10)

        self.update_charts()

    def update_charts(self, *args):
        for widget in self.chart_container.winfo_children():
            widget.destroy()

        exercise = self.exercise_dropdown.get()
        if exercise == "No Data":
            ctk.CTkLabel(self.chart_container, text="No exercise data found.", font=ThemeManager.FONT_BODY).pack(pady=100)
            return

        df = AnalyticsController.get_exercise_data(exercise)
        if df.empty:
            ctk.CTkLabel(self.chart_container, text="No session history for this exercise.", font=ThemeManager.FONT_BODY).pack(pady=100)
            return

        metric = self.metric_dropdown.get()
        column_map = {"Max Weight": "best_weight", "Estimated 1RM": "1rm_est", "Total Volume": "volume"}
        y_col = column_map[metric]

        # Chart Card 1: Primary Trend
        chart_card_1 = ctk.CTkFrame(self.chart_container, **ThemeManager.get_card_settings())
        chart_card_1.pack(fill="x", pady=10, padx=5)
        
        ctk.CTkLabel(chart_card_1, text=f"{exercise} - {metric} Progression", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")

        fig, ax = plt.subplots(figsize=(10, 5))
        
        # Plot with markers and line
        sns.lineplot(data=df, x="timestamp", y=y_col, marker="o", ax=ax, 
                     color=ThemeManager.ACCENT_BLUE, linewidth=3, markersize=10, 
                     markeredgecolor="white", markeredgewidth=1)
        
        # Highlight Personal Best
        max_idx = df[y_col].idxmax()
        max_val = df.loc[max_idx, y_col]
        max_date = df.loc[max_idx, "timestamp"]
        ax.annotate(f"PB: {max_val}", xy=(max_date, max_val), xytext=(10, 10),
                    textcoords='offset points', color=ThemeManager.ACCENT_GREEN,
                    fontweight='bold', arrowprops=dict(arrowstyle='->', color=ThemeManager.ACCENT_GREEN))

        self.style_plot(fig, ax)
        self.embed_plot(fig, chart_card_1)

        # Chart Card 2: Bodyweight (if available)
        bw_df = AnalyticsController.get_bodyweight_data(self.user)
        if not bw_df.empty:
            chart_card_2 = ctk.CTkFrame(self.chart_container, **ThemeManager.get_card_settings())
            chart_card_2.pack(fill="x", pady=10, padx=5)
            ctk.CTkLabel(chart_card_2, text="Bodyweight Progress", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")
            
            fig_bw, ax_bw = plt.subplots(figsize=(10, 4))
            sns.lineplot(data=bw_df, x="date", y="weight", marker="s", ax=ax_bw, color=ThemeManager.ACCENT_ORANGE, linewidth=2)
            self.style_plot(fig_bw, ax_bw)
            self.embed_plot(fig_bw, chart_card_2)

    def style_plot(self, fig, ax):
        # Professional Dark Theme Styling
        fig.patch.set_facecolor(ThemeManager.BG_CARD)
        ax.set_facecolor(ThemeManager.BG_CARD)
        
        ax.tick_params(colors=ThemeManager.TEXT_SECONDARY, labelsize=10)
        ax.xaxis.label.set_color(ThemeManager.TEXT_SECONDARY)
        ax.yaxis.label.set_color(ThemeManager.TEXT_SECONDARY)
        
        for spine in ax.spines.values():
            spine.set_edgecolor("#3d3d3d")
            spine.set_linewidth(1)
            
        ax.grid(True, linestyle='--', alpha=0.05, color='white')
        plt.tight_layout()

    def embed_plot(self, fig, parent):
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def show_empty_state(self):
        empty = ctk.CTkFrame(self, fg_color="transparent")
        empty.pack(expand=True, pady=100)
        ctk.CTkLabel(empty, text="Select a Profile to View Analytics", font=ThemeManager.FONT_H2).pack()
        ctk.CTkButton(empty, text="Go to Dashboard", command=lambda: self.master.master.load_view(Dashboard, "dashboard_btn")).pack(pady=20)

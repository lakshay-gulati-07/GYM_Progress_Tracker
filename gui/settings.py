import customtkinter as ctk
from tkinter import messagebox
from utils.theme_manager import ThemeManager
from utils.state_manager import StateManager
from utils.json_handler import load_json, save_json
from utils.excel_exporter import ReportingService
import os
import webbrowser

SETTINGS_FILE = "config/settings.json"

class Settings(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.state = StateManager()
        self.settings = load_json(SETTINGS_FILE)
        self.setup_ui()

    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 20))
        ctk.CTkLabel(header_frame, text="Application Settings", font=ThemeManager.FONT_H1, text_color=ThemeManager.TEXT_PRIMARY).pack(side="left")

        # Scrollable Settings Container
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=5)

        # Preferences Card
        pref_card = ctk.CTkFrame(container, **ThemeManager.get_card_settings())
        pref_card.pack(fill="x", pady=10, padx=5)
        
        ctk.CTkLabel(pref_card, text="General Preferences", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")
        
        # Units Setting
        unit_row = ctk.CTkFrame(pref_card, fg_color="transparent")
        unit_row.pack(fill="x", padx=25, pady=10)
        ctk.CTkLabel(unit_row, text="Measurement Units", font=ThemeManager.FONT_BODY).pack(side="left")
        
        current_unit = self.settings.get("units", "Metric (kg)")
        if current_unit == "kg": current_unit = "Metric (kg)"
        elif current_unit == "lbs": current_unit = "Imperial (lbs)"
        
        self.unit_toggle = ctk.CTkSegmentedButton(unit_row, values=["Metric (kg)", "Imperial (lbs)"],
                                                 selected_color=ThemeManager.ACCENT_BLUE,
                                                 unselected_color="#1a1a1a",
                                                 command=self.update_units)
        self.unit_toggle.set(current_unit)
        self.unit_toggle.pack(side="right")

        # Appearance Setting
        theme_row = ctk.CTkFrame(pref_card, fg_color="transparent")
        theme_row.pack(fill="x", padx=25, pady=(10, 20))
        ctk.CTkLabel(theme_row, text="Theme Mode", font=ThemeManager.FONT_BODY).pack(side="left")
        self.theme_menu = ctk.CTkOptionMenu(theme_row, values=["Dark", "Light", "System"],
                                           fg_color="#1a1a1a", button_color="#333333",
                                           command=self.change_appearance)
        self.theme_menu.set("Dark")
        self.theme_menu.pack(side="right")

        # Data Management Card
        data_card = ctk.CTkFrame(container, **ThemeManager.get_card_settings())
        data_card.pack(fill="x", pady=10, padx=5)
        
        ctk.CTkLabel(data_card, text="Data & Privacy", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")
        
        ctk.CTkButton(data_card, text="Export All Data (Excel)", fg_color="#333333", height=40, command=self.export_data).pack(pady=10, padx=25, fill="x")
        ctk.CTkButton(data_card, text="Create Local Backup", fg_color="#333333", height=40).pack(pady=10, padx=25, fill="x")
        ctk.CTkButton(data_card, text="Reset Application Data", fg_color="transparent", text_color="#e74c3c", border_width=1, border_color="#e74c3c", height=40).pack(pady=(10, 20), padx=25, fill="x")

        # About Card (Commercial Branding)
        about_card = ctk.CTkFrame(container, **ThemeManager.get_card_settings())
        about_card.pack(fill="x", pady=10, padx=5)
        
        ctk.CTkLabel(about_card, text="About GymProgressTracker Pro", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")
        
        brand_row = ctk.CTkFrame(about_card, fg_color="transparent")
        brand_row.pack(fill="x", padx=25)
        ctk.CTkLabel(brand_row, text="v2.1.0 Professional Edition", font=ThemeManager.FONT_BODY, text_color=ThemeManager.ACCENT_BLUE).pack(side="left")
        
        ctk.CTkLabel(about_card, text="Empowering athletes through data-driven performance tracking.", 
                     font=ThemeManager.FONT_BODY, text_color=ThemeManager.TEXT_SECONDARY).pack(padx=25, pady=(10, 5), anchor="w")
        
        ctk.CTkLabel(about_card, text="Designed and developed for the modern fitness enthusiast. \nTrack sets, estimate 1RM, and analyze volume trends in one unified suite.", 
                     font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY, justify="left").pack(padx=25, pady=(0, 20), anchor="w")

        # Support & Links
        footer = ctk.CTkFrame(about_card, fg_color="transparent")
        footer.pack(fill="x", padx=25, pady=(0, 25))
        ctk.CTkButton(footer, text="Send Feedback", width=120, height=30, fg_color="transparent", border_width=1, border_color="#3d3d3d", command=lambda: webbrowser.open("mailto:support@gympro.com")).pack(side="left", padx=(0, 10))
        ctk.CTkButton(footer, text="Visit Website", width=120, height=30, fg_color="transparent", border_width=1, border_color="#3d3d3d", command=lambda: webbrowser.open("https://gympro.app")).pack(side="left")

    def update_units(self, value):
        unit = "kg" if "Metric" in value else "lbs"
        self.settings["units"] = unit
        save_json(SETTINGS_FILE, self.settings)
        self.state.settings["units"] = unit

    def change_appearance(self, new_theme):
        ctk.set_appearance_mode(new_theme)

    def export_data(self):
        user_name = self.state.get_user_name()
        if not user_name:
            messagebox.showwarning("Error", "Please log in to export data.")
            return
            
        path = ReportingService.get_default_export_path(user_name)
        if ReportingService.export_to_excel(path):
            messagebox.showinfo("Export Successful", f"Your progress has been exported to:\n{os.path.abspath(path)}")
        else:
            messagebox.showerror("Export Failed", "An error occurred while generating the report.")

import customtkinter as ctk

class ThemeManager:
    # Primary Palette
    BG_DARK = "#1a1a1a"
    BG_CARD = "#2b2b2b"
    ACCENT_BLUE = "#3498db"
    ACCENT_GREEN = "#2ecc71"
    ACCENT_ORANGE = "#e67e22"
    ACCENT_PURPLE = "#9b59b6"
    ACCENT_RED = "#e74c3c"
    TEXT_PRIMARY = "#ffffff"
    TEXT_SECONDARY = "#b0b0b0"
    
    # Fonts
    FONT_FAMILY = "Helvetica"
    FONT_H1 = ("Helvetica", 32, "bold")
    FONT_H2 = ("Helvetica", 24, "bold")
    FONT_H3 = ("Helvetica", 18, "bold")
    FONT_BODY = ("Helvetica", 14)
    FONT_SMALL = ("Helvetica", 12)

    # Icon Config
    ICON_SIZE = (20, 20)
    ICON_PATH = "assets/icons/"

    @staticmethod
    def apply_theme():
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

    @classmethod
    def get_card_settings(cls):
        return {
            "fg_color": cls.BG_CARD,
            "corner_radius": 15,
            "border_width": 1,
            "border_color": "#3d3d3d"
        }

    @staticmethod
    def get_bmi_color(category):
        colors = {
            "Underweight": "#3498db",
            "Normal": "#2ecc71",
            "Overweight": "#f1c40f",
            "Obese": "#e67e22",
            "Extremely Obese": "#e74c3c"
        }
        return colors.get(category, "#ffffff")

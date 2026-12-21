import customtkinter as ctk
from utils.theme_manager import ThemeManager

class ModernCard(ctk.CTkFrame):
    def __init__(self, parent, title="", value="", icon=None, accent_color=ThemeManager.ACCENT_BLUE, **kwargs):
        super().__init__(parent, **ThemeManager.get_card_settings(), **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        
        # Header with Title
        self.title_label = ctk.CTkLabel(self, text=title, font=ThemeManager.FONT_SMALL, 
                                       text_color=ThemeManager.TEXT_SECONDARY, anchor="w")
        self.title_label.pack(pady=(15, 0), padx=20, anchor="w")
        
        # Value
        self.value_label = ctk.CTkLabel(self, text=value, font=ThemeManager.FONT_H2, 
                                       text_color=ThemeManager.TEXT_PRIMARY, anchor="w")
        self.value_label.pack(pady=(0, 15), padx=20, anchor="w")
        
        # Accent Border at Bottom
        self.accent_bar = ctk.CTkFrame(self, height=4, fg_color=accent_color, corner_radius=0)
        self.accent_bar.pack(side="bottom", fill="x")

class StatCard(ModernCard):
    def __init__(self, parent, title, value, trend=None, **kwargs):
        super().__init__(parent, title, value, **kwargs)
        
        if trend:
            trend_color = ThemeManager.ACCENT_GREEN if "+" in trend else "#e74c3c"
            self.trend_label = ctk.CTkLabel(self, text=trend, font=ThemeManager.FONT_SMALL, text_color=trend_color)
            self.trend_label.place(relx=0.9, rely=0.2, anchor="ne")

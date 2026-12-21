import customtkinter as ctk
from tkinter import messagebox
from controllers.user_controller import ActiveUserManager, UserController
from utils.bmi_calculator import BMICalculator
from utils.theme_manager import ThemeManager
from utils.state_manager import StateManager
from datetime import datetime

class UserProfile(ctk.CTkFrame):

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
        ctk.CTkLabel(header_frame, text=f"Profile Management", font=ThemeManager.FONT_H1, text_color=ThemeManager.TEXT_PRIMARY).pack(side="left")

        # Scrollable Content
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=5)

        # Profile Card
        profile_card = ctk.CTkFrame(container, **ThemeManager.get_card_settings())
        profile_card.pack(fill="x", pady=10, padx=5)
        
        ctk.CTkLabel(profile_card, text=f"User: {self.user.name}", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")

        # Info Grid
        info_frame = ctk.CTkFrame(profile_card, fg_color="transparent")
        info_frame.pack(fill="x", padx=25, pady=10)
        info_frame.grid_columnconfigure((0, 1), weight=1)

        self.age_entry = self.create_styled_entry(info_frame, "Age", str(self.user.age or ""), 0, 0)
        self.gender_entry = self.create_styled_entry(info_frame, "Gender", self.user.gender or "", 0, 1)
        self.height_entry = self.create_styled_entry(info_frame, "Height (cm)", str(self.user.height or ""), 1, 0)
        
        current_weight = self.user.weight_history[-1]["weight"] if self.user.weight_history else ""
        self.weight_entry = self.create_styled_entry(info_frame, "Current Weight (kg)", str(current_weight), 1, 1)

        # Action Buttons
        btn_row = ctk.CTkFrame(profile_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=25, pady=(20, 25))
        
        ctk.CTkButton(btn_row, text="Update Profile", font=ThemeManager.FONT_BODY,
                      fg_color=ThemeManager.ACCENT_BLUE, hover_color="#2980b9", height=45,
                      command=self.update_profile).pack(side="left", fill="x", expand=True, padx=(0, 10))

        # BMI & Health Stats Card
        self.bmi_card = ctk.CTkFrame(container, **ThemeManager.get_card_settings())
        self.bmi_card.pack(fill="x", pady=10, padx=5)
        self.update_bmi_display()

    def create_styled_entry(self, parent, label_text, initial_value, row, col):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(frame, text=label_text, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(anchor="w", padx=5)
        entry = ctk.CTkEntry(frame, height=40, font=ThemeManager.FONT_BODY, border_color="#3d3d3d")
        entry.insert(0, initial_value)
        entry.pack(fill="x", pady=(5, 0))
        return entry

    def update_bmi_display(self):
        for widget in self.bmi_card.winfo_children():
            widget.destroy()

        ctk.CTkLabel(self.bmi_card, text="Health Metrics", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")

        if self.user.height and self.user.weight_history:
            weight = self.user.weight_history[-1]["weight"]
            bmi = BMICalculator.calculate_bmi(weight, self.user.height)
            category = BMICalculator.get_category(bmi)
            color = ThemeManager.get_bmi_color(category)

            metrics_frame = ctk.CTkFrame(self.bmi_card, fg_color="transparent")
            metrics_frame.pack(fill="x", padx=25, pady=(0, 10))
            
            # Display BMI prominently
            bmi_val_label = ctk.CTkLabel(metrics_frame, text=str(bmi), font=("Helvetica", 42, "bold"), text_color=color)
            bmi_val_label.pack(side="left", padx=(0, 20))
            
            info_subframe = ctk.CTkFrame(metrics_frame, fg_color="transparent")
            info_subframe.pack(side="left")
            ctk.CTkLabel(info_subframe, text="Current BMI Score", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(anchor="w")
            ctk.CTkLabel(info_subframe, text=category, font=ThemeManager.FONT_BODY, text_color=color).pack(anchor="w")

            # Visual Gauge
            gauge_frame = ctk.CTkFrame(self.bmi_card, fg_color="transparent")
            gauge_frame.pack(fill="x", padx=25, pady=(0, 25))
            
            # Map BMI to 0-1 scale (range 15 to 40)
            progress = max(0, min(1, (bmi - 15) / 25))
            gauge = ctk.CTkProgressBar(gauge_frame, height=12, progress_color=color, fg_color="#1a1a1a")
            gauge.set(progress)
            gauge.pack(fill="x")
            
            labels_row = ctk.CTkFrame(gauge_frame, fg_color="transparent")
            labels_row.pack(fill="x", pady=5)
            ctk.CTkLabel(labels_row, text="15", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left")
            ctk.CTkLabel(labels_row, text="40+", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="right")
        else:
            ctk.CTkLabel(self.bmi_card, text="Complete your profile to unlock BMI tracking.", 
                         font=ThemeManager.FONT_BODY, text_color=ThemeManager.TEXT_SECONDARY).pack(pady=(0, 25), padx=25, anchor="w")

    def update_profile(self):
        try:
            self.user.age = int(self.age_entry.get()) if self.age_entry.get() else None
            self.user.gender = self.gender_entry.get()
            self.user.height = float(self.height_entry.get()) if self.height_entry.get() else None

            new_weight = float(self.weight_entry.get()) if self.weight_entry.get() else None
            if new_weight:
                if not self.user.weight_history or self.user.weight_history[-1]["weight"] != new_weight:
                    self.user.weight_history.append({
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "weight": new_weight
                    })

            UserController.save_user(self.user)
            self.update_bmi_display()
            messagebox.showinfo("Success", "Profile updated successfully!")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values for age, height, and weight.")

    def show_empty_state(self):
        empty = ctk.CTkFrame(self, fg_color="transparent")
        empty.pack(expand=True, pady=100)
        ctk.CTkLabel(empty, text="No User Profile Selected", font=ThemeManager.FONT_H2).pack()
        ctk.CTkButton(empty, text="Go to Dashboard", command=lambda: self.master.master.load_dashboard()).pack(pady=20)

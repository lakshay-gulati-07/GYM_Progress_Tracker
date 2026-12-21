import customtkinter as ctk
from tkinter import messagebox
from controllers.template_controller import TemplateController
from models.template_model import Template, TemplateExercise
from utils.theme_manager import ThemeManager

class TemplateManager(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.setup_ui()

    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 20))
        ctk.CTkLabel(header_frame, text="Routine Templates", font=ThemeManager.FONT_H1, text_color=ThemeManager.TEXT_PRIMARY).pack(side="left")

        # Main Layout
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=2)

        # Left Column: Saved Templates List
        left_card = ctk.CTkFrame(content_frame, **ThemeManager.get_card_settings())
        left_card.grid(row=0, column=0, padx=10, sticky="nsew")
        
        ctk.CTkLabel(left_card, text="Saved Templates", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")
        
        self.templates_list_frame = ctk.CTkScrollableFrame(left_card, fg_color="transparent")
        self.templates_list_frame.pack(fill="both", expand=True, padx=15, pady=10)

        # Right Column: Editor
        right_card = ctk.CTkFrame(content_frame, **ThemeManager.get_card_settings())
        right_card.grid(row=0, column=1, padx=10, sticky="nsew")
        
        ctk.CTkLabel(right_card, text="Template Editor", font=ThemeManager.FONT_H2).pack(pady=(20, 10), padx=25, anchor="w")

        # Name Entry
        self.template_name = ctk.CTkEntry(right_card, placeholder_text="Template Name (e.g. Bro Split - Chest)", 
                                         height=45, font=ThemeManager.FONT_BODY, border_color="#3d3d3d")
        self.template_name.pack(fill="x", padx=25, pady=10)

        # Exercises List Header
        headers = ctk.CTkFrame(right_card, fg_color="transparent")
        headers.pack(fill="x", padx=25, pady=(10, 0))
        ctk.CTkLabel(headers, text="EXERCISE", width=200, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY, anchor="w").pack(side="left", padx=5)
        ctk.CTkLabel(headers, text="SETS", width=60, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left", padx=5)
        ctk.CTkLabel(headers, text="TARGET REPS", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left", padx=5)

        self.exercise_scroll = ctk.CTkScrollableFrame(right_card, fg_color="transparent")
        self.exercise_scroll.pack(fill="both", expand=True, padx=20, pady=5)

        self.template_exercises_ui = []

        # Footer Actions
        footer = ctk.CTkFrame(right_card, fg_color="transparent")
        footer.pack(fill="x", padx=25, pady=(10, 20))
        
        ctk.CTkButton(footer, text="+ Add Exercise", font=ThemeManager.FONT_BODY,
                      fg_color="transparent", border_width=1, border_color=ThemeManager.ACCENT_BLUE,
                      text_color=ThemeManager.ACCENT_BLUE, height=40,
                      command=self.add_exercise_to_template).pack(side="left", padx=5)
                      
        ctk.CTkButton(footer, text="Save Template", font=ThemeManager.FONT_BODY,
                      fg_color=ThemeManager.ACCENT_BLUE, height=40,
                      command=self.save_template).pack(side="right", padx=5)

        self.load_templates_list()
        self.add_exercise_to_template()

    def load_templates_list(self):
        for widget in self.templates_list_frame.winfo_children():
            widget.destroy()

        templates = TemplateController.get_templates()
        for t in templates:
            frame = ctk.CTkFrame(self.templates_list_frame, fg_color="#1a1a1a", corner_radius=10)
            frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(frame, text=t.name, font=ThemeManager.FONT_BODY, anchor="w").pack(side="left", padx=15, fill="x", expand=True, pady=12)
            
            delete_btn = ctk.CTkButton(frame, text="Delete", width=60, height=30,
                                       fg_color="transparent", text_color="#e74c3c", hover_color="#321e1e",
                                       command=lambda name=t.name: self.delete_template(name))
            delete_btn.pack(side="right", padx=10)

    def add_exercise_to_template(self):
        row = ctk.CTkFrame(self.exercise_scroll, fg_color="transparent")
        row.pack(fill="x", pady=2)

        name_entry = ctk.CTkEntry(row, placeholder_text="Exercise", width=200, height=35, border_color="#3d3d3d")
        name_entry.pack(side="left", padx=5)

        sets_entry = ctk.CTkEntry(row, placeholder_text="0", width=60, height=35, border_color="#3d3d3d")
        sets_entry.pack(side="left", padx=5)

        reps_entry = ctk.CTkEntry(row, placeholder_text="e.g. 8-12", width=120, height=35, border_color="#3d3d3d")
        reps_entry.pack(side="left", padx=5)

        remove_btn = ctk.CTkButton(row, text="X", width=30, height=35,
                                  fg_color="transparent", text_color="#e74c3c", hover_color="#321e1e",
                                  command=lambda: self.remove_exercise_row(row, exercise_ui))
        remove_btn.pack(side="right", padx=5)

        exercise_ui = {"frame": row, "name": name_entry, "sets": sets_entry, "reps": reps_entry}
        self.template_exercises_ui.append(exercise_ui)

    def remove_exercise_row(self, frame, ui):
        frame.destroy()
        if ui in self.template_exercises_ui:
            self.template_exercises_ui.remove(ui)

    def save_template(self):
        name = self.template_name.get().strip()
        if not name:
            messagebox.showwarning("Missing Name", "Please enter a template name.")
            return

        exercises = []
        for ui in self.template_exercises_ui:
            ex_name = ui["name"].get().strip()
            if not ex_name: continue
            try:
                sets = int(ui["sets"].get())
                reps = ui["reps"].get().strip()
                exercises.append(TemplateExercise(name=ex_name, target_sets=sets, target_reps=reps))
            except ValueError:
                continue

        if not exercises:
            messagebox.showwarning("Empty Template", "Please add at least one valid exercise.")
            return

        template = Template(name=name, exercises=exercises)
        TemplateController.save_template(template)
        messagebox.showinfo("Success", "Template saved!")
        self.load_templates_list()

        # Reset UI
        self.template_name.delete(0, 'end')
        for widget in self.exercise_scroll.winfo_children():
            widget.destroy()
        self.template_exercises_ui = []
        self.add_exercise_to_template()

    def delete_template(self, name):
        if messagebox.askyesno("Confirm Delete", f"Permanently delete template '{name}'?"):
            TemplateController.delete_template(name)
            self.load_templates_list()

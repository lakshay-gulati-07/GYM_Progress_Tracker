import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import logging
import threading
import time
from controllers.user_controller import ActiveUserManager
from controllers.workout_controller import WorkoutController
from controllers.template_controller import TemplateController
from controllers.analytics_controller import AnalyticsController
from models.workout_model import Workout, Exercise, Set
from utils.theme_manager import ThemeManager
from utils.state_manager import StateManager

logger = logging.getLogger(__name__)

class WorkoutLogger(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.state = StateManager()
        self.user = self.state.current_user
        self.timer_running = False
        
        # Load unique exercises for suggestions
        self.suggested_exercises = WorkoutController.get_unique_exercises()
        
        if not self.user:
            self.show_empty_state()
            return

        self.setup_ui()

    def setup_ui(self):
        # Header Area
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=(10, 20))

        ctk.CTkLabel(header_frame, text="Log Workout", font=ThemeManager.FONT_H1, text_color=ThemeManager.TEXT_PRIMARY).pack(side="left")
        
        # Action Buttons
        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.pack(side="right")
        
        ctk.CTkButton(btn_frame, text="Save Workout", font=ThemeManager.FONT_BODY, 
                      fg_color=ThemeManager.ACCENT_BLUE, height=40, width=140,
                      command=self.save_workout).pack(side="right", padx=10)
        
        ctk.CTkButton(btn_frame, text="+ Add Exercise", font=ThemeManager.FONT_BODY,
                      fg_color="transparent", border_width=1, border_color=ThemeManager.ACCENT_BLUE,
                      text_color=ThemeManager.ACCENT_BLUE, height=40,
                      command=self.add_exercise_row).pack(side="right", padx=10)

        # Progress & Global Timer Row
        info_row = ctk.CTkFrame(self, fg_color="transparent")
        info_row.pack(fill="x", padx=10, pady=(0, 20))
        
        self.progress_bar = ctk.CTkProgressBar(info_row, height=8, fg_color="#2b2b2b", progress_color=ThemeManager.ACCENT_GREEN)
        self.progress_bar.set(0)
        self.progress_bar.pack(side="left", fill="x", expand=True, padx=(0, 20))
        
        self.timer_label = ctk.CTkLabel(info_row, text="⏱ 00:00", font=ThemeManager.FONT_BODY, text_color=ThemeManager.ACCENT_ORANGE)
        self.timer_label.pack(side="right", padx=10)
        
        self.progress_label = ctk.CTkLabel(info_row, text="Progress: 0%", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY)
        self.progress_label.pack(side="right")

        # Scrollable Exercise List
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True, padx=5)

        self.exercises_ui = []
        self.add_exercise_row()

    def add_exercise_row(self, name="", target_sets=1):
        ex_card = ctk.CTkFrame(self.scroll_frame, **ThemeManager.get_card_settings())
        ex_card.pack(fill="x", pady=10, padx=5)

        # Exercise Header
        top_row = ctk.CTkFrame(ex_card, fg_color="transparent")
        top_row.pack(fill="x", padx=20, pady=(15, 10))

        name_entry = ctk.CTkEntry(top_row, placeholder_text="Exercise Name (e.g. Bench Press)", 
                                  font=ThemeManager.FONT_BODY, width=350, height=40,
                                  border_color="#3d3d3d", fg_color="#1a1a1a")
        name_entry.insert(0, name)
        name_entry.pack(side="left")
        
        # Simple Autocomplete logic (could be improved with a real dropdown later)
        name_entry.bind("<KeyRelease>", lambda e: self.update_progress())

        # Rest Timer Trigger
        ctk.CTkButton(top_row, text="⏱ Start Rest", width=100, height=32,
                      fg_color="#333333", font=ThemeManager.FONT_SMALL,
                      command=lambda: self.start_rest_timer(60)).pack(side="left", padx=20)

        remove_btn = ctk.CTkButton(top_row, text="Remove", width=80, height=32,
                                   fg_color="transparent", text_color="#e74c3c", hover_color="#321e1e",
                                   command=lambda: self.remove_exercise(ex_card, ex_ui))
        remove_btn.pack(side="right")

        # Sets Container
        sets_container = ctk.CTkFrame(ex_card, fg_color="transparent")
        sets_container.pack(fill="x", padx=20, pady=5)
        
        # Column Headers
        headers = ctk.CTkFrame(sets_container, fg_color="transparent")
        headers.pack(fill="x", pady=5)
        ctk.CTkLabel(headers, text="SET", width=40, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left", padx=5)
        ctk.CTkLabel(headers, text="TYPE", width=100, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left", padx=5)
        ctk.CTkLabel(headers, text="WEIGHT (KG)", width=100, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left", padx=5)
        ctk.CTkLabel(headers, text="REPS", width=100, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left", padx=5)
        ctk.CTkLabel(headers, text="EST. 1RM", width=100, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(side="left", padx=5)

        sets_list = []
        ex_ui = {"frame": ex_card, "name_entry": name_entry, "sets_container": sets_container, "sets": sets_list}
        self.exercises_ui.append(ex_ui)

        # Footer Actions
        footer = ctk.CTkFrame(ex_card, fg_color="transparent")
        footer.pack(fill="x", padx=20, pady=(5, 15))
        
        ctk.CTkButton(footer, text="+ Add Set", width=100, height=30,
                      fg_color="#333333", hover_color="#444444", font=ThemeManager.FONT_SMALL,
                      command=lambda: self.add_set_row(sets_container, sets_list)).pack(side="left")

        # Start with target sets
        for _ in range(max(1, target_sets)):
            self.add_set_row(sets_container, sets_list)
        
        self.update_progress()

    def add_set_row(self, container, sets_list):
        set_num = len(sets_list) + 1
        row = ctk.CTkFrame(container, fg_color="transparent")
        row.pack(fill="x", pady=2)

        ctk.CTkLabel(row, text=str(set_num), width=40, font=ThemeManager.FONT_BODY).pack(side="left", padx=5)
        
        type_menu = ctk.CTkOptionMenu(row, values=["Working", "Warmup", "Drop Set", "Failure"],
                                     width=100, height=35, fg_color="#1a1a1a", button_color="#333333")
        type_menu.set("Working")
        type_menu.pack(side="left", padx=5)
        
        weight_entry = ctk.CTkEntry(row, width=100, height=35, placeholder_text="0", border_color="#3d3d3d")
        weight_entry.pack(side="left", padx=5)
        
        reps_entry = ctk.CTkEntry(row, width=100, height=35, placeholder_text="0", border_color="#3d3d3d")
        reps_entry.pack(side="left", padx=5)

        orm_label = ctk.CTkLabel(row, text="-", width=100, font=ThemeManager.FONT_SMALL, text_color=ThemeManager.ACCENT_BLUE)
        orm_label.pack(side="left", padx=5)

        # Carry over weight
        if set_num > 1:
            prev_weight = sets_list[-1]["weight"].get()
            weight_entry.insert(0, prev_weight)

        def update_orm(*args):
            try:
                w = float(weight_entry.get())
                r = int(reps_entry.get())
                if w > 0 and r > 0:
                    orm = AnalyticsController.estimate_1rm([Set(reps=r, weight=w)])
                    orm_label.configure(text=f"{orm} kg")
                else: orm_label.configure(text="-")
            except ValueError:
                orm_label.configure(text="-")
            self.update_progress()

        weight_entry.bind("<KeyRelease>", update_orm)
        reps_entry.bind("<KeyRelease>", update_orm)

        sets_list.append({"weight": weight_entry, "reps": reps_entry, "type": type_menu, "orm_label": orm_label, "frame": row})

    def start_rest_timer(self, seconds):
        if self.timer_running: return
        self.timer_running = True
        
        def run_timer(count):
            while count >= 0 and self.timer_running:
                mins, secs = divmod(count, 60)
                self.timer_label.configure(text=f"⏱ {mins:02d}:{secs:02d}", text_color=ThemeManager.ACCENT_ORANGE)
                time.sleep(1)
                count -= 1
            self.timer_running = False
            self.timer_label.configure(text="⏱ 00:00", text_color=ThemeManager.ACCENT_GREEN)
            
        threading.Thread(target=run_timer, args=(seconds,), daemon=True).start()

    def update_progress(self):
        total = len(self.exercises_ui)
        if total == 0:
            self.progress_bar.set(0)
            self.progress_label.configure(text="Progress: 0%")
            return

        completed = 0
        for ex in self.exercises_ui:
            if ex["name_entry"].get().strip() and any(s["weight"].get() and s["reps"].get() for s in ex["sets"]):
                completed += 1
        
        val = completed / total
        self.progress_bar.set(val)
        self.progress_label.configure(text=f"Progress: {int(val*100)}%")

    def remove_exercise(self, frame, ex_ui):
        frame.destroy()
        if ex_ui in self.exercises_ui:
            self.exercises_ui.remove(ex_ui)
        self.update_progress()

    def save_workout(self):
        workout_exercises = []
        total_volume = 0
        total_sets = 0
        
        for ex_ui in self.exercises_ui:
            name = ex_ui["name_entry"].get().strip()
            if not name: continue

            sets = []
            for s in ex_ui["sets"]:
                try:
                    w = s["weight"].get().strip()
                    r = s["reps"].get().strip()
                    stype = s["type"].get()
                    if w and r:
                        weight = float(w)
                        reps = int(r)
                        sets.append(Set(reps=reps, weight=weight, set_type=stype))
                        total_volume += weight * reps
                        total_sets += 1
                except ValueError: continue

            if sets:
                workout_exercises.append(Exercise(name=name, sets=sets))

        if not workout_exercises:
            messagebox.showwarning("Empty", "Please enter some workout data.")
            return

        workout = Workout(name=f"Training {datetime.now().strftime('%d %b')}", exercises=workout_exercises)
        if WorkoutController.log_workout(workout):
            self.show_summary_modal(total_volume, total_sets)
            self.master.master.load_view(Dashboard, "dashboard_btn")
        else:
            messagebox.showerror("Error", "Could not save workout.")

    def show_summary_modal(self, volume, sets):
        modal = ctk.CTkToplevel(self)
        modal.title("Workout Complete!")
        modal.geometry("400x350")
        modal.attributes("-topmost", True)
        modal.configure(fg_color=ThemeManager.BG_DARK)
        
        content = ctk.CTkFrame(modal, fg_color="transparent")
        content.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(content, text="🎉", font=("Helvetica", 64)).pack()
        ctk.CTkLabel(content, text="Great Session!", font=ThemeManager.FONT_H1).pack(pady=10)
        
        stats_frame = ctk.CTkFrame(content, fg_color="transparent")
        stats_frame.pack(pady=20)
        
        v_frame = ctk.CTkFrame(stats_frame, fg_color="#1a1a1a", corner_radius=10, width=120, height=80)
        v_frame.pack(side="left", padx=10)
        v_frame.pack_propagate(False)
        ctk.CTkLabel(v_frame, text="VOLUME", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(pady=(10, 0))
        ctk.CTkLabel(v_frame, text=f"{int(volume)}kg", font=ThemeManager.FONT_H2, text_color=ThemeManager.ACCENT_BLUE).pack()
        
        s_frame = ctk.CTkFrame(stats_frame, fg_color="#1a1a1a", corner_radius=10, width=120, height=80)
        s_frame.pack(side="left", padx=10)
        s_frame.pack_propagate(False)
        ctk.CTkLabel(s_frame, text="SETS", font=ThemeManager.FONT_SMALL, text_color=ThemeManager.TEXT_SECONDARY).pack(pady=(10, 0))
        ctk.CTkLabel(s_frame, text=str(sets), font=ThemeManager.FONT_H2, text_color=ThemeManager.ACCENT_GREEN).pack()
        
        ctk.CTkButton(content, text="Done", font=ThemeManager.FONT_BODY, 
                      fg_color=ThemeManager.ACCENT_BLUE, height=40, width=200,
                      command=modal.destroy).pack(pady=20)

    def show_empty_state(self):
        empty = ctk.CTkFrame(self, fg_color="transparent")
        empty.pack(expand=True)
        ctk.CTkLabel(empty, text="No User Profile Selected", font=ThemeManager.FONT_H2).pack()
        ctk.CTkButton(empty, text="Return to Dashboard", command=lambda: self.master.master.load_view(Dashboard, "dashboard_btn")).pack(pady=20)

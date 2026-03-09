import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import tkinter.font as tkfont
import json
import os
from datetime import datetime, timedelta
import random

# ==========================================
# 1. DESIGN SYSTEM - MODERN COLOR PALETTE
# ==========================================
COLORS = {
    "primary": "#2c3e50",
    "secondary": "#34495e",
    "accent": "#3498db",
    "success": "#27ae60",
    "danger": "#e74c3c",
    "warning": "#f39c12",
    "info": "#9b59b6",
    "light": "#ecf0f1",
    "dark": "#1a252f",
    "white": "#ffffff",
    "gray": "#95a5a6",
    "light_gray": "#bdc3c7",
    "expired": "#e74c3c",
    "urgent": "#c0392b",
    "completed_bg": "#d5f4e6",
    "pending_bg": "#fef9e7"
}

# ==========================================
# 2. DATA MODELS
# ==========================================
class Task:
    def __init__(self, title, desc, category, priority, deadline, 
                 task_id=None, completed=False, created_at=None, completed_at=None):
        self.id = task_id or random.randint(10000, 99999)
        self.title = title
        self.desc = desc
        self.category = category
        self.priority = priority
        self.deadline = deadline
        self.completed = completed
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.completed_at = completed_at

    def is_expired(self):
        try:
            deadline_dt = datetime.strptime(self.deadline, "%Y-%m-%d %H:%M")
            return datetime.now() > deadline_dt and not self.completed
        except:
            return False

    def is_urgent(self):
        try:
            deadline_dt = datetime.strptime(self.deadline, "%Y-%m-%d %H:%M")
            diff = deadline_dt - datetime.now()
            return diff.total_seconds() < 86400 and diff.total_seconds() > 0 and not self.completed
        except:
            return False

    def time_remaining(self):
        try:
            deadline_dt = datetime.strptime(self.deadline, "%Y-%m-%d %H:%M")
            diff = deadline_dt - datetime.now()
            if diff.total_seconds() <= 0:
                return "EXPIRED"
            days = diff.days
            hours = diff.seconds // 3600
            minutes = (diff.seconds % 3600) // 60
            if days > 0:
                return f"{days}d {hours}h left"
            elif hours > 0:
                return f"{hours}h {minutes}m left"
            else:
                return f"{minutes}m left"
        except:
            return "Unknown"

    def to_dict(self):
        return self.__dict__

# ==========================================
# 3. TASK CARD COMPONENT
# ==========================================
class TaskCard(tk.Frame):
    def __init__(self, parent, task, manager, refresh_callback, is_completed_section=False):
        self.task = task
        self.manager = manager
        self.refresh_callback = refresh_callback
        self.is_completed_section = is_completed_section
        
        if is_completed_section:
            bg_color = COLORS["completed_bg"]
            border_color = COLORS["success"]
        elif task.is_expired():
            bg_color = "#fadbd8"
            border_color = COLORS["expired"]
        elif task.is_urgent():
            bg_color = COLORS["pending_bg"]
            border_color = COLORS["urgent"]
        else:
            bg_color = COLORS["white"]
            border_color = COLORS["light_gray"]
        
        super().__init__(parent, bg=bg_color, padx=12, pady=10, 
                        highlightbackground=border_color, highlightthickness=2, bd=0)
        
        priority_colors = {"High": COLORS["danger"], "Medium": COLORS["warning"], "Low": COLORS["accent"]}
        p_color = priority_colors.get(task.priority, COLORS["gray"])
        if task.is_expired():
            p_color = COLORS["expired"]
        
        # Left accent strip
        tk.Frame(self, bg=p_color, width=5).pack(side="left", fill="y", padx=(0, 12))
        
        # Content
        content = tk.Frame(self, bg=bg_color)
        content.pack(side="left", fill="both", expand=True)
        
        # Title
        title_font = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        if task.completed:
            title_font = tkfont.Font(family="Segoe UI", size=11, weight="bold", overstrike=1)
        
        title_color = COLORS["success"] if task.completed else COLORS["primary"]
        if task.is_expired() and not task.completed:
            title_color = COLORS["expired"]
        
        title_frame = tk.Frame(content, bg=bg_color)
        title_frame.pack(fill="x")
        
        status_icon = "✓" if task.completed else "○"
        status_color = COLORS["success"] if task.completed else COLORS["gray"]
        tk.Label(title_frame, text=status_icon, fg=status_color, bg=bg_color, 
                font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 5))
        
        tk.Label(title_frame, text=task.title.upper(), bg=bg_color, fg=title_color, 
                font=title_font, anchor="w").pack(side="left", fill="x")
        
        # Description
        if task.desc:
            tk.Label(content, text=task.desc, bg=bg_color, fg=COLORS["secondary"], 
                    font=("Segoe UI", 9), anchor="w", wraplength=350).pack(fill="x", pady=(2, 0))
        
        # Meta
        meta_frame = tk.Frame(content, bg=bg_color)
        meta_frame.pack(fill="x", pady=(6, 0))
        
        # Category badge
        cat_colors = {"Work": "#3498db", "Personal": "#9b59b6", "Study": "#e67e22", 
                     "Health": "#1abc9c", "General": "#95a5a6"}
        tk.Label(meta_frame, text=f" {task.category} ", bg=cat_colors.get(task.category, COLORS["gray"]), 
                fg="white", font=("Segoe UI", 8, "bold"), bd=0).pack(side="left", padx=(0, 8))
        
        # Priority badge
        tk.Label(meta_frame, text=f" {task.priority} ", bg=p_color, fg="white", 
                font=("Segoe UI", 8, "bold"), bd=0).pack(side="left", padx=(0, 8))
        
        # Time
        if task.completed:
            time_text = f"Done: {task.completed_at}"
            time_color = COLORS["success"]
        else:
            time_text = f"📅 {task.deadline} | ⏱ {self.task.time_remaining()}"
            time_color = COLORS["expired"] if task.is_expired() else (COLORS["urgent"] if task.is_urgent() else COLORS["accent"])
        
        tk.Label(meta_frame, text=time_text, bg=bg_color, fg=time_color, 
                font=("Segoe UI", 8, "bold"), anchor="w").pack(side="left")
        
        # Buttons
        btns = tk.Frame(self, bg=bg_color)
        btns.pack(side="right", padx=8)
        
        if not is_completed_section:
            tk.Button(btns, text="✓", command=self.complete_task, bg=COLORS["success"], 
                     fg="white", bd=0, font=("Segoe UI", 10, "bold"), cursor="hand2",
                     width=3, height=1).pack(side="left", padx=2)
            tk.Button(btns, text="✎", command=self.edit_task, bg=COLORS["accent"], 
                     fg="white", bd=0, font=("Segoe UI", 10, "bold"), cursor="hand2",
                     width=3, height=1).pack(side="left", padx=2)
            tk.Button(btns, text="🗑", command=self.delete_task, bg=COLORS["danger"], 
                     fg="white", bd=0, font=("Segoe UI", 10, "bold"), cursor="hand2",
                     width=3, height=1).pack(side="left", padx=2)
        else:
            tk.Button(btns, text="↩", command=self.undo_task, bg=COLORS["warning"], 
                     fg="white", bd=0, font=("Segoe UI", 10, "bold"), cursor="hand2",
                     width=3, height=1).pack(side="left", padx=2)
            tk.Button(btns, text="🗑", command=self.delete_task, bg=COLORS["danger"], 
                     fg="white", bd=0, font=("Segoe UI", 10, "bold"), cursor="hand2",
                     width=3, height=1).pack(side="left", padx=2)

    def complete_task(self):
        self.task.completed = True
        self.task.completed_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.manager.save()
        self.refresh_callback()

    def undo_task(self):
        self.task.completed = False
        self.task.completed_at = None
        self.manager.save()
        self.refresh_callback()

    def delete_task(self):
        if messagebox.askyesno("Confirm", f"Delete '{self.task.title}'?"):
            self.manager.tasks = [t for t in self.manager.tasks if t.id != self.task.id]
            self.manager.save()
            self.refresh_callback()

    def edit_task(self):
        EditTaskDialog(self.manager.root, self.task, self.manager, self.refresh_callback)

# ==========================================
# 4. EDIT DIALOG
# ==========================================
class EditTaskDialog(tk.Toplevel):
    def __init__(self, parent, task, manager, refresh_callback):
        super().__init__(parent)
        self.task = task
        self.manager = manager
        self.refresh_callback = refresh_callback
        
        self.title("Edit Task")
        self.geometry("400x450")
        self.configure(bg=COLORS["white"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 200
        y = (self.winfo_screenheight() // 2) - 225
        self.geometry(f"+{x}+{y}")
        
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        tk.Frame(self, bg=COLORS["accent"], height=50).pack(fill="x")
        tk.Label(self, text="EDIT TASK", fg="white", bg=COLORS["accent"], 
                font=("Segoe UI", 14, "bold")).place(x=20, y=12)
        
        form = tk.Frame(self, bg=COLORS["white"], padx=25, pady=15)
        form.pack(fill="both", expand=True)
        
        fields = [
            ("TITLE", "title_ent"),
            ("DESCRIPTION", "desc_ent"),
            ("DEADLINE (YYYY-MM-DD HH:MM)", "dl_ent")
        ]
        
        for label, attr in fields:
            tk.Label(form, text=label, fg=COLORS["primary"], bg=COLORS["white"], 
                    font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x", pady=(10, 3))
            setattr(self, attr, tk.Entry(form, font=("Segoe UI", 11), bd=2, 
                                        relief="groove", fg=COLORS["primary"]))
            getattr(self, attr).pack(fill="x", ipady=4)
        
        # Category & Priority in one row
        row = tk.Frame(form, bg=COLORS["white"])
        row.pack(fill="x", pady=(10, 0))
        
        tk.Label(row, text="CATEGORY", fg=COLORS["primary"], bg=COLORS["white"], 
                font=("Segoe UI", 9, "bold"), anchor="w").pack(side="left")
        tk.Label(row, text="PRIORITY", fg=COLORS["primary"], bg=COLORS["white"], 
                font=("Segoe UI", 9, "bold"), anchor="w").pack(side="left", padx=(120, 0))
        
        row2 = tk.Frame(form, bg=COLORS["white"])
        row2.pack(fill="x", pady=(3, 10))
        
        self.cat_cb = ttk.Combobox(row2, values=["Work", "Personal", "Study", "Health", "General"], 
                                  state="readonly", font=("Segoe UI", 10), width=15)
        self.cat_cb.pack(side="left")
        
        self.prio_cb = ttk.Combobox(row2, values=["High", "Medium", "Low"], 
                                   state="readonly", font=("Segoe UI", 10), width=12)
        self.prio_cb.pack(side="left", padx=(15, 0))
        
        # Buttons
        btn_frame = tk.Frame(form, bg=COLORS["white"])
        btn_frame.pack(fill="x", pady=(15, 0))
        
        tk.Button(btn_frame, text="SAVE", bg=COLORS["success"], fg="white", 
                 font=("Segoe UI", 11, "bold"), bd=0, pady=8, cursor="hand2",
                 command=self.save).pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        tk.Button(btn_frame, text="CANCEL", bg=COLORS["gray"], fg="white", 
                 font=("Segoe UI", 11, "bold"), bd=0, pady=8, cursor="hand2",
                 command=self.destroy).pack(side="left", expand=True, fill="x")

    def load_data(self):
        self.title_ent.insert(0, self.task.title)
        self.desc_ent.insert(0, self.task.desc)
        self.dl_ent.insert(0, self.task.deadline)
        self.cat_cb.set(self.task.category)
        self.prio_cb.set(self.task.priority)

    def save(self):
        title = self.title_ent.get().strip()
        deadline = self.dl_ent.get().strip()
        
        if not title or not deadline:
            messagebox.showwarning("Error", "Title and Deadline required!")
            return
        
        try:
            datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        except:
            messagebox.showerror("Error", "Use YYYY-MM-DD HH:MM format!")
            return
        
        self.task.title = title
        self.task.desc = self.desc_ent.get().strip()
        self.task.category = self.cat_cb.get()
        self.task.deadline = deadline
        self.task.priority = self.prio_cb.get()
        
        self.manager.save()
        self.refresh_callback()
        self.destroy()
        messagebox.showinfo("Success", "Task updated!")

# ==========================================
# 5. MAIN APP
# ==========================================
class TaskProAdvance:
    def __init__(self, root):
        self.root = root
        self.root.title("TaskPro Advance")
        self.root.geometry("1200x750")
        self.root.configure(bg=COLORS["light"])
        self.root.minsize(1000, 600)
        
        self.tasks = self.load_data()
        self.filter_category = "All"
        self.filter_priority = "All"
        self.search_query = ""
        
        self.setup_ui()
        self.refresh_lists()
        self.update_stats()
        self.check_notifications()
        self.auto_save()

    def load_data(self):
        if os.path.exists("tasks_v3.json"):
            try:
                with open("tasks_v3.json", "r", encoding="utf-8") as f:
                    return [Task(**d) for d in json.load(f)]
            except:
                return []
        return []

    def save(self):
        try:
            with open("tasks_v3.json", "w", encoding="utf-8") as f:
                json.dump([t.to_dict() for t in self.tasks], f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error", f"Save failed: {str(e)}")

    def auto_save(self):
        self.save()
        self.root.after(300000, self.auto_save)

    def setup_ui(self):
        self.create_header()
        self.create_sidebar()
        self.create_main_area()

    def create_header(self):
        header = tk.Frame(self.root, bg=COLORS["primary"], height=60)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        tk.Label(header, text="📋 TaskPro", fg=COLORS["white"], 
                bg=COLORS["primary"], font=("Segoe UI", 18, "bold")).pack(side="left", padx=25)
        tk.Label(header, text="Advance", fg=COLORS["accent"], 
                bg=COLORS["primary"], font=("Segoe UI", 18, "bold")).pack(side="left")
        
        # Stats
        self.stats_frame = tk.Frame(header, bg=COLORS["primary"])
        self.stats_frame.pack(side="right", padx=25)
        
        self.stat_labels = {}
        for name in ["Total", "Active", "Done", "Expired"]:
            f = tk.Frame(self.stats_frame, bg=COLORS["primary"], padx=12)
            f.pack(side="left")
            self.stat_labels[name] = {
                "value": tk.Label(f, text="0", fg=COLORS["accent"], bg=COLORS["primary"], 
                                 font=("Segoe UI", 16, "bold")),
                "label": tk.Label(f, text=name, fg=COLORS["light_gray"], bg=COLORS["primary"], 
                                 font=("Segoe UI", 8))
            }
            self.stat_labels[name]["value"].pack()
            self.stat_labels[name]["label"].pack()

    def create_sidebar(self):
        """Create scrollable sidebar with add form and filters"""
        # Sidebar container with fixed width
        sidebar_container = tk.Frame(self.root, bg=COLORS["white"], width=320)
        sidebar_container.pack(side="left", fill="y")
        sidebar_container.pack_propagate(False)
        
        # Canvas for scrolling
        canvas = tk.Canvas(sidebar_container, bg=COLORS["white"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(sidebar_container, orient="vertical", command=canvas.yview)
        
        self.sidebar_content = tk.Frame(canvas, bg=COLORS["white"], padx=20, pady=15)
        self.sidebar_content.bind("<Configure>", 
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=self.sidebar_content, anchor="nw", width=300 , height=400)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Mouse wheel
        def on_scroll(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_scroll)
        self.sidebar_content.bind("<MouseWheel>", on_scroll)
        
        # === ADD TASK SECTION (Simplified) ===
        tk.Label(self.sidebar_content, text="➕ QUICK ADD", fg=COLORS["primary"], 
                bg=COLORS["white"], font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 12))
        
        # Title only required
        tk.Label(self.sidebar_content, text="Task Title *", fg=COLORS["secondary"], 
                bg=COLORS["white"], font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.title_ent = tk.Entry(self.sidebar_content, font=("Segoe UI", 11), bd=2, 
                                 relief="groove", fg=COLORS["primary"])
        self.title_ent.pack(fill="x", pady=(3, 10), ipady=5)
        
        # Optional description
        tk.Label(self.sidebar_content, text="Description (optional)", fg=COLORS["secondary"], 
                bg=COLORS["white"], font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.desc_ent = tk.Entry(self.sidebar_content, font=("Segoe UI", 11), bd=2, 
                                relief="groove", fg=COLORS["primary"])
        self.desc_ent.pack(fill="x", pady=(3, 10), ipady=5)
        
        # Category & Priority in one row
        row1 = tk.Frame(self.sidebar_content, bg=COLORS["white"])
        row1.pack(fill="x", pady=(5, 0))
        
        tk.Label(row1, text="Category", fg=COLORS["secondary"], bg=COLORS["white"], 
                font=("Segoe UI", 9, "bold"), anchor="w").pack(side="left")
        tk.Label(row1, text="Priority", fg=COLORS["secondary"], bg=COLORS["white"], 
                font=("Segoe UI", 9, "bold"), anchor="w").pack(side="left", padx=(100, 0))
        
        row2 = tk.Frame(self.sidebar_content, bg=COLORS["white"])
        row2.pack(fill="x", pady=(3, 10))
        
        self.cat_cb = ttk.Combobox(row2, values=["Work", "Personal", "Study", "Health", "General"], 
                                  state="readonly", font=("Segoe UI", 10), width=13)
        self.cat_cb.set("General")
        self.cat_cb.pack(side="left")
        
        self.prio_cb = ttk.Combobox(row2, values=["High", "Medium", "Low"], 
                                   state="readonly", font=("Segoe UI", 10), width=10)
        self.prio_cb.set("Medium")
        self.prio_cb.pack(side="left", padx=(10, 0))
        
        # Deadline with quick buttons
        tk.Label(self.sidebar_content, text="Deadline", fg=COLORS["secondary"], 
                bg=COLORS["white"], font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        
        dl_frame = tk.Frame(self.sidebar_content, bg=COLORS["white"])
        dl_frame.pack(fill="x", pady=(3, 5))
        
        self.dl_ent = tk.Entry(dl_frame, font=("Segoe UI", 11), bd=2, 
                              relief="groove", fg=COLORS["primary"], width=18)
        self.dl_ent.insert(0, (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d 12:00"))
        self.dl_ent.pack(side="left")
        
        # Quick deadline buttons
        quick_frame = tk.Frame(self.sidebar_content, bg=COLORS["white"])
        quick_frame.pack(fill="x", pady=(0, 12))
        
        quick_times = [
            ("Today", 0),
            ("+1d", 1),
            ("+3d", 3),
            ("+1w", 7)
        ]
        
        for label, days in quick_times:
            btn = tk.Button(quick_frame, text=label, bg=COLORS["light_gray"], fg=COLORS["primary"],
                          font=("Segoe UI", 8, "bold"), bd=0, cursor="hand2",
                          command=lambda d=days: self.set_quick_deadline(d))
            btn.pack(side="left", padx=(0, 5))
        
        # Add button
        tk.Button(self.sidebar_content, text="ADD TASK", bg=COLORS["accent"], fg="white", 
                 font=("Segoe UI", 12, "bold"), bd=0, pady=10, cursor="hand2",
                 activebackground="#2471a3", command=self.add_task).pack(fill="x", pady=5)
        
        # Separator
        ttk.Separator(self.sidebar_content, orient="horizontal").pack(fill="x", pady=15)
        
        # === FILTERS SECTION ===
        tk.Label(self.sidebar_content, text="🔍 FILTERS", fg=COLORS["primary"], 
                bg=COLORS["white"], font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 12))
        
        # Category filter
        tk.Label(self.sidebar_content, text="Category", fg=COLORS["secondary"], 
                bg=COLORS["white"], font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.filter_cat_cb = ttk.Combobox(self.sidebar_content, 
            values=["All", "Work", "Personal", "Study", "Health", "General"], 
            state="readonly", font=("Segoe UI", 11))
        self.filter_cat_cb.set("All")
        self.filter_cat_cb.pack(fill="x", pady=(3, 10), ipady=3)
        self.filter_cat_cb.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Priority filter
        tk.Label(self.sidebar_content, text="Priority", fg=COLORS["secondary"], 
                bg=COLORS["white"], font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.filter_prio_cb = ttk.Combobox(self.sidebar_content, 
            values=["All", "High", "Medium", "Low"], 
            state="readonly", font=("Segoe UI", 11))
        self.filter_prio_cb.set("All")
        self.filter_prio_cb.pack(fill="x", pady=(3, 10), ipady=3)
        self.filter_prio_cb.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())
        
        # Search
        tk.Label(self.sidebar_content, text="Search", fg=COLORS["secondary"], 
                bg=COLORS["white"], font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x")
        self.search_ent = tk.Entry(self.sidebar_content, font=("Segoe UI", 11), bd=2, 
                                  relief="groove", fg=COLORS["primary"])
        self.search_ent.pack(fill="x", pady=(3, 10), ipady=5)
        self.search_ent.bind("<KeyRelease>", lambda e: self.apply_filters())
        
        # Clear button
        tk.Button(self.sidebar_content, text="CLEAR FILTERS", bg=COLORS["gray"], fg="white", 
                 font=("Segoe UI", 10, "bold"), bd=0, pady=8, cursor="hand2",
                 command=self.clear_filters).pack(fill="x", pady=5)

    def set_quick_deadline(self, days):
        """Set deadline to today + days"""
        new_date = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d %H:%M")
        self.dl_ent.delete(0, tk.END)
        self.dl_ent.insert(0, new_date)

    def create_main_area(self):
        main = tk.Frame(self.root, bg=COLORS["light"])
        main.pack(side="right", fill="both", expand=True, padx=15, pady=15)
        
        # Notebook tabs
        self.notebook = ttk.Notebook(main)
        self.notebook.pack(fill="both", expand=True)
        
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background=COLORS["light"])
        style.configure('TNotebook.Tab', font=('Segoe UI', 11, 'bold'), padding=[20, 8])
        style.map('TNotebook.Tab', background=[('selected', COLORS["accent"])], 
                 foreground=[('selected', 'white')])
        
        # Active tab
        self.active_frame = tk.Frame(self.notebook, bg=COLORS["light"])
        self.notebook.add(self.active_frame, text="📋 Active Tasks")
        self.setup_list(self.active_frame, False)
        
        # Completed tab
        self.completed_frame = tk.Frame(self.notebook, bg=COLORS["light"])
        self.notebook.add(self.completed_frame, text="✅ Completed")
        self.setup_list(self.completed_frame, True)

    def setup_list(self, parent, is_completed):
        header = "ACTIVE TASKS" if not is_completed else "COMPLETED TASKS"
        color = COLORS["warning"] if not is_completed else COLORS["success"]
        tk.Label(parent, text=header, font=("Segoe UI", 16, "bold"), 
                bg=COLORS["light"], fg=color).pack(anchor="w", pady=(0, 10))
        
        container = tk.Frame(parent, bg=COLORS["light"])
        container.pack(fill="both", expand=True)
        
        canvas = tk.Canvas(container, bg=COLORS["light"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        
        if is_completed:
            self.completed_list = tk.Frame(canvas, bg=COLORS["light"])
            frame = self.completed_list
        else:
            self.active_list = tk.Frame(canvas, bg=COLORS["light"])
            frame = self.active_list
        
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw", width=780)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    def add_task(self):
        title = self.title_ent.get().strip()
        deadline = self.dl_ent.get().strip()
        
        if not title:
            messagebox.showwarning("Error", "Please enter a task title!")
            return
        
        try:
            datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        except:
            messagebox.showerror("Error", "Use YYYY-MM-DD HH:MM format!")
            return
        
        task = Task(
            title=title,
            desc=self.desc_ent.get().strip(),
            category=self.cat_cb.get(),
            priority=self.prio_cb.get(),
            deadline=deadline
        )
        
        self.tasks.append(task)
        self.save()
        self.refresh_lists()
        self.update_stats()
        
        # Clear only title and desc
        self.title_ent.delete(0, tk.END)
        self.desc_ent.delete(0, tk.END)
        
        messagebox.showinfo("Success", f"'{title}' added!")

    def refresh_lists(self):
        # Clear
        for w in self.active_list.winfo_children(): w.destroy()
        for w in self.completed_list.winfo_children(): w.destroy()
        
        active_tasks = []
        completed_tasks = []
        
        for task in self.tasks:
            if self.filter_category != "All" and task.category != self.filter_category:
                continue
            if self.filter_priority != "All" and task.priority != self.filter_priority:
                continue
            if self.search_query and self.search_query.lower() not in task.title.lower():
                continue
            
            if task.completed:
                completed_tasks.append(task)
            else:
                active_tasks.append(task)
        
        # Sort
        active_tasks.sort(key=lambda x: (not x.is_urgent(), x.deadline))
        completed_tasks.sort(key=lambda x: x.completed_at or "", reverse=True)
        
        # Display
        if active_tasks:
            for t in active_tasks:
                TaskCard(self.active_list, t, self, self.on_update, False).pack(fill="x", pady=6, padx=3)
        else:
            self.show_empty(self.active_list, "No active tasks")
        
        if completed_tasks:
            for t in completed_tasks:
                TaskCard(self.completed_list, t, self, self.on_update, True).pack(fill="x", pady=6, padx=3)
        else:
            self.show_empty(self.completed_list, "No completed tasks")

    def show_empty(self, parent, msg):
        f = tk.Frame(parent, bg=COLORS["light"], height=150)
        f.pack(fill="x", pady=40)
        tk.Label(f, text="📭", font=("Segoe UI", 40), bg=COLORS["light"], fg=COLORS["gray"]).pack()
        tk.Label(f, text=msg, font=("Segoe UI", 12), bg=COLORS["light"], fg=COLORS["gray"]).pack()

    def on_update(self):
        self.refresh_lists()
        self.update_stats()

    def apply_filters(self):
        self.filter_category = self.filter_cat_cb.get()
        self.filter_priority = self.filter_prio_cb.get()
        self.search_query = self.search_ent.get().strip()
        self.refresh_lists()

    def clear_filters(self):
        self.filter_cat_cb.set("All")
        self.filter_prio_cb.set("All")
        self.search_ent.delete(0, tk.END)
        self.search_query = ""
        self.refresh_lists()

    def update_stats(self):
        total = len(self.tasks)
        active = len([t for t in self.tasks if not t.completed])
        completed = len([t for t in self.tasks if t.completed])
        expired = len([t for t in self.tasks if t.is_expired()])
        
        self.stat_labels["Total"]["value"].config(text=str(total))
        self.stat_labels["Active"]["value"].config(text=str(active))
        self.stat_labels["Done"]["value"].config(text=str(completed))
        self.stat_labels["Expired"]["value"].config(text=str(expired))

    def check_notifications(self):
        now = datetime.now()
        urgent = []
        
        for task in self.tasks:
            if not task.completed and not task.is_expired():
                try:
                    dl = datetime.strptime(task.deadline, "%Y-%m-%d %H:%M")
                    diff = dl - now
                    if 0 < diff.total_seconds() < 3600:
                        urgent.append(task.title)
                except:
                    pass
        
        if urgent:
            msg = "\n• ".join(urgent[:3])
            if len(urgent) > 3:
                msg += f"\n... and {len(urgent)-3} more"
            messagebox.showwarning("⏰ Deadline Alert!", f"Due within 1 hour:\n\n• {msg}")
        
        self.root.after(600000, self.check_notifications)

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskProAdvance(root)
    root.mainloop()
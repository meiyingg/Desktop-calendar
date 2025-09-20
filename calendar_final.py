# -*- coding: utf-8 -*-
import tkinter as tk
import tkinter.simpledialog as simpledialog
import tkinter.messagebox as messagebox
import datetime
import calendar
import json
from pathlib import Path

try:
    import win32gui
    import win32con
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    print("Install pywin32 for desktop wallpaper mode: pip install pywin32")

class SimpleCalendar:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Desktop Calendar")
        self.root.geometry("450x500+100+100")
        self.root.overrideredirect(True)
        self.root.configure(bg="#2c3e50")
        self.root.attributes('-alpha', 0.85)
        
        # Data storage for todos
        self.data_dir = Path.home() / ".desktop_calendar"
        self.data_dir.mkdir(exist_ok=True)
        self.todos_file = self.data_dir / "todos.json"
        self.todos = self.load_todos()
        
        self.current_date = datetime.date.today()
        self.create_widgets()
        
        self.root.after(100, self.apply_desktop_mode)
        
    def create_widgets(self):
        header = tk.Frame(self.root, bg="#2c3e50")
        header.pack(fill="x", pady=10)
        
        tk.Button(header, text="<", command=self.prev_month, 
                 bg="#3498db", fg="white", width=3).pack(side="left", padx=10)
        
        self.month_label = tk.Label(header, text="", bg="#2c3e50", fg="white", 
                                   font=("Arial", 14, "bold"))
        self.month_label.pack(side="left", expand=True)
        
        tk.Button(header, text=">", command=self.next_month,
                 bg="#3498db", fg="white", width=3).pack(side="right", padx=10)
        
        tk.Button(header, text="X", command=self.close_app,
                 bg="#e74c3c", fg="white", width=3).pack(side="right", padx=(5,0))
        
        self.cal_frame = tk.Frame(self.root, bg="#2c3e50")
        self.cal_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Create weekday headers
        weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, day in enumerate(weekdays):
            tk.Label(self.cal_frame, text=day, bg="#34495e", fg="white",
                    font=("Arial", 10, "bold"), width=6, height=1).grid(row=0, column=i, padx=1, pady=1)
        
        # Create day buttons (6 weeks x 7 days)
        self.day_buttons = []
        for week in range(1, 7):  # Start from row 1 (row 0 is weekday headers)
            week_buttons = []
            for day in range(7):
                btn = tk.Button(self.cal_frame, text="", width=8, height=4,
                               font=("Arial", 8), bg="#ecf0f1", fg="#2c3e50",
                               relief="raised", bd=1, cursor="hand2", wraplength=50,
                               justify="left", anchor="nw")
                btn.grid(row=week, column=day, padx=1, pady=1, sticky="nsew")
                week_buttons.append(btn)
            self.day_buttons.append(week_buttons)
        
        # Configure grid weights
        for i in range(7):
            self.cal_frame.columnconfigure(i, weight=1)
        for i in range(7):  # 7 rows total (1 header + 6 weeks)
            self.cal_frame.rowconfigure(i, weight=1)
        
        self.setup_dragging(header)
        self.setup_context_menu()
        
        self.update_calendar()
        
    def update_calendar(self):
        # Clear all day buttons
        for week in self.day_buttons:
            for btn in week:
                btn.config(text="", state="disabled", bg="#ecf0f1", command=None)
            
        month_name = calendar.month_name[self.current_date.month]
        self.month_label.config(text=f"{month_name} {self.current_date.year}")
        
        # Get calendar data
        cal_data = calendar.monthcalendar(self.current_date.year, self.current_date.month)
        today = datetime.date.today()
        
        # Fill calendar with day buttons
        for week_idx, week in enumerate(cal_data):
            for day_idx, day in enumerate(week):
                if day == 0:
                    continue
                    
                btn = self.day_buttons[week_idx][day_idx]
                
                # Get todo text for this day
                date_key = f"{self.current_date.year}-{self.current_date.month:02d}-{day:02d}"
                todos = self.todos.get(date_key, [])
                
                # Create button text with day number and todos
                if todos:
                    # Show first todo (truncated) and count if more
                    first_todo = todos[0][:15] + "..." if len(todos[0]) > 15 else todos[0]
                    if len(todos) > 1:
                        btn_text = f"{day}\n{first_todo}\n+{len(todos)-1} more"
                    else:
                        btn_text = f"{day}\n{first_todo}"
                else:
                    btn_text = str(day)
                
                btn.config(text=btn_text, state="normal",
                          command=lambda d=day: self.day_clicked(d))
                
                # Highlight today
                if (self.current_date.year == today.year and 
                    self.current_date.month == today.month and 
                    day == today.day):
                    btn.config(bg="#3498db", fg="white", font=("Arial", 9, "bold"))
                elif todos:  # Has todos
                    btn.config(bg="#f39c12", fg="white", font=("Arial", 8))
                else:
                    btn.config(bg="#ecf0f1", fg="#2c3e50", font=("Arial", 8))
        
    def prev_month(self):
        if self.current_date.month == 1:
            self.current_date = self.current_date.replace(year=self.current_date.year-1, month=12)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month-1)
        self.update_calendar()
    
    def next_month(self):
        if self.current_date.month == 12:
            self.current_date = self.current_date.replace(year=self.current_date.year+1, month=1)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month+1)
        self.update_calendar()
    
    def day_clicked(self, day):
        """Handle day button click - add/view todos"""
        date_key = f"{self.current_date.year}-{self.current_date.month:02d}-{day:02d}"
        
        # Temporarily bring to front for input
        self.bring_to_front()
        
        # Show existing todos or add new one
        existing_todos = self.todos.get(date_key, [])
        if existing_todos:
            # Show existing todos with option to add more
            todo_list = "\n".join(f"? {todo}" for todo in existing_todos)
            action = messagebox.askyesnocancel(
                "Todos", 
                f"Todos for {self.current_date.month}/{day}:\n\n{todo_list}\n\nAdd new todo?",
                default=messagebox.YES
            )
            if action is None:  # Cancel
                self.send_to_desktop()
                return
            elif not action:  # No - just view
                self.send_to_desktop()
                return
        
        # Add new todo
        todo = simpledialog.askstring("Add Todo", 
                                     f"New todo for {self.current_date.month}/{day}:")
        
        if todo and todo.strip():
            if date_key not in self.todos:
                self.todos[date_key] = []
            self.todos[date_key].append(todo.strip())
            self.save_todos()
            self.update_calendar()
        
        # Send back to desktop
        self.send_to_desktop()
    
    def load_todos(self):
        """Load todos from JSON file"""
        if self.todos_file.exists():
            try:
                with open(self.todos_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading todos: {e}")
                return {}
        return {}
    
    def save_todos(self):
        """Save todos to JSON file"""
        try:
            with open(self.todos_file, 'w', encoding='utf-8') as f:
                json.dump(self.todos, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving todos: {e}")
    
    def setup_dragging(self, widget):
        def start_drag(event):
            self.drag_start_x = event.x
            self.drag_start_y = event.y
            
        def on_drag(event):
            x = self.root.winfo_x() + (event.x - self.drag_start_x)
            y = self.root.winfo_y() + (event.y - self.drag_start_y)
            self.root.geometry(f"+{x}+{y}")
        
        widget.bind("<Button-1>", start_drag)
        widget.bind("<B1-Motion>", on_drag)
    
    def setup_context_menu(self):
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Bring to Front", command=self.bring_to_front)
        self.context_menu.add_command(label="Send to Desktop", command=self.send_to_desktop)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Exit", command=self.close_app)
        
        def show_menu(event):
            try:
                self.context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.context_menu.grab_release()
        
        self.root.bind("<Button-3>", show_menu)
    
    def apply_desktop_mode(self):
        if HAS_WIN32:
            try:
                hwnd = self.root.winfo_id()
                win32gui.SetWindowPos(
                    hwnd, win32con.HWND_BOTTOM, 0, 0, 0, 0,
                    win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE
                )
                
                extended_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
                win32gui.SetWindowLong(
                    hwnd, win32con.GWL_EXSTYLE, 
                    extended_style | win32con.WS_EX_NOACTIVATE | win32con.WS_EX_TOOLWINDOW
                )
                
                self.root.attributes('-topmost', False)
                print("Desktop wallpaper mode activated!")
            except Exception as e:
                print(f"Desktop mode failed: {e}")
    
    def bring_to_front(self):
        self.root.attributes('-topmost', True)
        self.root.lift()
        
    def send_to_desktop(self):
        self.root.attributes('-topmost', False)
        self.apply_desktop_mode()
    
    def close_app(self):
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    print("Starting Desktop Calendar Widget...")
    if HAS_WIN32:
        print("Desktop wallpaper mode available!")
    else:
        print("Install pywin32 for desktop wallpaper mode: pip install pywin32")
    
    app = SimpleCalendar()
    app.run()
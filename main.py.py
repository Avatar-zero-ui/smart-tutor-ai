import tkinter as tk
from tkinter import messagebox, ttk
import pandas as pd
import sqlite3
from datetime import datetime
import os

# Data Visualization Libraries
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# --- STYLE PALETTE ---
COLOR_BG      = "#F0F4F8"  # Soft Blue-Grey
COLOR_NAV     = "#2D3E50"  # Deep Charcoal
COLOR_CARD    = "#FFFFFF"  # Pure White
COLOR_TEXT    = "#1A202C"  # Near Black
COLOR_PRIMARY = "#4A90E2"  # Calm Blue
COLOR_SUCCESS = "#48BB78"  # Soft Green
COLOR_ACCENT  = "#ED8936"  # Friendly Orange

class SmartTutor:
    def __init__(self, root):
        self.root = root
        self.root.title("SMART TUTOR - Advanced Learning System")
        self.root.geometry("1000x900")
        self.root.configure(bg=COLOR_BG)
        
        self.user_name = None
        self.init_db()
        self.load_data()

        # Custom Styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=COLOR_CARD, fieldbackground=COLOR_CARD, rowheight=30, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#E2E8F0", font=("Segoe UI", 10, "bold"))

        # Global Top Navigation Bar
        self.nav = tk.Frame(self.root, bg=COLOR_NAV, height=60)
        self.nav.pack(side="top", fill="x")
        tk.Label(self.nav, text="✨ SMART TUTOR", fg="white", bg=COLOR_NAV, font=("Segoe UI", 16, "bold")).pack(side="left", padx=30, pady=15)
        
        # Main Content Container
        self.container = tk.Frame(self.root, bg=COLOR_BG)
        self.container.pack(fill="both", expand=True, padx=40, pady=20)

        self.show_home()

    def init_db(self):
        """Initialize the SQLite database."""
        conn = sqlite3.connect("tutor_system.db")
        conn.execute("""CREATE TABLE IF NOT EXISTS results 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, subject TEXT, 
             score INTEGER, total INTEGER, percentage REAL, date TEXT)""")
        conn.commit()
        conn.close()

    def load_data(self):
        """Load question bank and resource links."""
        if os.path.exists("question_bank.csv"):
            self.df_q = pd.read_csv("question_bank.csv")
        else:
            # Create dummy data if file doesn't exist for demonstration
            data = {
                "Question": ["What is 5+5?", "Capital of France?", "Who wrote Hamlet?", "Derivative of x^2?"],
                "Option_A": ["10", "Berlin", "Dickens", "x"],
                "Option_B": ["12", "Paris", "Shakespeare", "2x"],
                "Option_C": ["8", "Madrid", "Austen", "x^2"],
                "Option_D": ["15", "Rome", "Orwell", "2"],
                "Correct": ["A", "B", "B", "B"],
                "Subject": ["General Knowledge", "General Knowledge", "Literature", "Calculus"]
            }
            self.df_q = pd.DataFrame(data)
            self.df_q.to_csv("question_bank.csv", index=False)
        
        self.df_m = pd.DataFrame({
            "Subject": ["General Knowledge", "Literature", "Calculus"],
            "Basic_Link": ["Video: Intro to Facts", "Video: Intro to Plays", "Video: Basic Calculus"],
            "Advanced_Link": ["Documentary: World History", "Lecture: Shakespearean Themes", "Advanced Calculus Proofs"]
        })

    def clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    # --- SCREEN: MAIN HUB ---
    def show_home(self):
        self.clear()
        content = tk.Frame(self.container, bg=COLOR_BG)
        content.place(relx=0.5, rely=0.4, anchor="center")

        tk.Label(content, text="Welcome to SmartTutor AI", font=("Segoe UI", 24, "bold"), bg=COLOR_BG, fg=COLOR_TEXT).pack(pady=(0, 40))
        
        card_frame = tk.Frame(content, bg=COLOR_BG)
        card_frame.pack()

        for role, desc, cmd, col in [("STUDENT", "Learn and take a quiz", self.show_student_login, COLOR_PRIMARY), 
                                     ("TEACHER", "Review performance logs", self.show_teacher_dashboard, COLOR_NAV)]:
            card = tk.Frame(card_frame, bg=COLOR_CARD, padx=40, pady=40, highlightthickness=1, highlightbackground="#D1D9E6")
            card.pack(side="left", padx=20)
            tk.Label(card, text=role, font=("Segoe UI", 12, "bold"), bg=COLOR_CARD).pack()
            tk.Label(card, text=desc, font=("Segoe UI", 9), bg=COLOR_CARD, fg="#718096").pack(pady=5)
            tk.Button(card, text="Enter Portal", bg=col, fg="white", font=("Segoe UI", 10, "bold"), 
                      bd=0, padx=20, pady=10, cursor="hand2", command=cmd).pack(pady=15)

    # --- STUDENT SECTION ---
    def show_student_login(self):
        self.clear()
        box = tk.Frame(self.container, bg=COLOR_CARD, padx=40, pady=40, highlightthickness=1, highlightbackground="#D1D9E6")
        box.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(box, text="Enter Student Name", font=("Segoe UI", 12, "bold"), bg=COLOR_CARD).pack(pady=10)
        self.name_ent = tk.Entry(box, font=("Segoe UI", 14), width=25, bd=0, highlightthickness=1, highlightbackground="#CBD5E0")
        self.name_ent.pack(pady=10, ipady=8)
        tk.Button(box, text="Login", bg=COLOR_PRIMARY, fg="white", font=("Segoe UI", 12, "bold"), command=self.show_student_dashboard, bd=0, pady=12).pack(fill="x", pady=10)
        tk.Button(box, text="← Back", bg=COLOR_CARD, fg="#A0AEC0", command=self.show_home, bd=0).pack()

    def show_student_dashboard(self):
        if not self.user_name: self.user_name = self.name_ent.get().strip()
        if not self.user_name: return

        self.clear()
        conn = sqlite3.connect("tutor_system.db")
        history = pd.read_sql_query(f"SELECT * FROM results WHERE name='{self.user_name}' ORDER BY id DESC LIMIT 1", conn)
        conn.close()

        tk.Label(self.container, text=f"Welcome, {self.user_name}!", font=("Segoe UI", 24, "bold"), bg=COLOR_BG, fg=COLOR_TEXT).pack(pady=10, anchor="w")

        status_bar = tk.Frame(self.container, bg="#E2E8F0", pady=15, padx=20)
        status_bar.pack(fill="x", pady=10)
        msg = f"Last Session: Scored {history.iloc[0]['percentage']}%" if not history.empty else "Ready for your first quiz?"
        tk.Label(status_bar, text=msg, font=("Segoe UI", 10, "bold"), bg="#E2E8F0", fg=COLOR_NAV).pack(side="left")

        panel = tk.Frame(self.container, bg=COLOR_CARD, padx=30, pady=30, highlightthickness=1, highlightbackground="#D1D9E6")
        panel.pack(fill="both", expand=True, pady=20)
        
        subjects = self.df_q["Subject"].unique().tolist()
        self.sub_var = tk.StringVar(value=subjects[0] if subjects else "")
        tk.Label(panel, text="Select Subject:", font=("Segoe UI", 12, "bold"), bg=COLOR_CARD).pack(anchor="w")
        ttk.Combobox(panel, textvariable=self.sub_var, values=subjects, font=("Segoe UI", 12), state="readonly").pack(fill="x", pady=20, ipady=5)
        tk.Button(panel, text="🚀 START QUIZ", bg=COLOR_SUCCESS, fg="white", font=("Segoe UI", 12, "bold"), pady=15, bd=0, command=self.start_quiz).pack(fill="x")
        tk.Button(self.container, text="Logout", fg="#E53E3E", bg=COLOR_BG, bd=0, command=self.logout).pack(pady=10)

    def logout(self):
        self.user_name = None
        self.show_home()

    # --- QUIZ ENGINE ---
    def start_quiz(self):
        subject = self.sub_var.get()
        filtered = self.df_q[self.df_q["Subject"] == subject]
        self.quiz_data = filtered.sample(min(5, len(filtered))).to_dict("records")
        self.idx, self.score, self.current_subject = 0, 0, subject
        self.render_q()

    def render_q(self):
        self.clear()
        if self.idx < len(self.quiz_data):
            q = self.quiz_data[self.idx]
            tk.Label(self.container, text=f"Question {self.idx+1}/{len(self.quiz_data)}", bg=COLOR_BG, fg=COLOR_PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="e")
            q_frame = tk.Frame(self.container, bg=COLOR_CARD, padx=30, pady=40, highlightthickness=1, highlightbackground="#D1D9E6")
            q_frame.pack(fill="x", pady=20)
            tk.Label(q_frame, text=q["Question"], font=("Segoe UI", 14), bg=COLOR_CARD, wraplength=700).pack()
            for o in ['A', 'B', 'C', 'D']:
                tk.Button(self.container, text=f"{o}. {q[f'Option_{o}']}", font=("Segoe UI", 11), bg=COLOR_CARD, anchor="w", padx=30, pady=12, bd=1, relief="flat", command=lambda opt=o: self.handle_ans(opt)).pack(fill="x", pady=5)
        else:
            self.finish_quiz()

    def handle_ans(self, opt):
        if opt == self.quiz_data[self.idx]["Correct"]: self.score += 1
        self.idx += 1
        self.render_q()

    def finish_quiz(self):
        percent = (self.score / len(self.quiz_data)) * 100
        conn = sqlite3.connect("tutor_system.db")
        conn.execute("INSERT INTO results (name, subject, score, total, percentage, date) VALUES (?,?,?,?,?,?)",
                     (self.user_name, self.current_subject, self.score, len(self.quiz_data), percent, datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
        conn.close()
        
        self.clear()
        res_card = tk.Frame(self.container, bg=COLOR_CARD, padx=50, pady=50, highlightthickness=1, highlightbackground="#D1D9E6")
        res_card.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(res_card, text=f"{percent:.0f}%", font=("Segoe UI", 48, "bold"), bg=COLOR_CARD, fg=COLOR_SUCCESS).pack()
        tk.Button(res_card, text="Back to Dashboard", bg=COLOR_NAV, fg="white", font=("Segoe UI", 10, "bold"), padx=30, pady=12, bd=0, command=self.show_student_dashboard).pack(pady=20)

    # --- TEACHER DASHBOARD: MULTI-GRAPH VERSION ---
    def show_teacher_dashboard(self):
        self.clear()
        header = tk.Frame(self.container, bg=COLOR_BG)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="📈 Advanced Analytics Hub", font=("Segoe UI", 22, "bold"), bg=COLOR_BG).pack(side="left")
        tk.Button(header, text="← Home", bg=COLOR_CARD, command=self.show_home, padx=15).pack(side="right")

        conn = sqlite3.connect("tutor_system.db")
        df = pd.read_sql_query("SELECT * FROM results", conn)
        conn.close()

        if df.empty:
            tk.Label(self.container, text="No data available yet.", font=("Segoe UI", 14), bg=COLOR_BG).pack(pady=100)
            return

        # Figure with 3 Subplots
        fig = plt.figure(figsize=(10, 5), dpi=85)
        fig.patch.set_facecolor(COLOR_BG)
        
        # 1. Bar Chart: Performance by Subject
        ax1 = fig.add_subplot(121)
        avg_scores = df.groupby('subject')['percentage'].mean()
        avg_scores.plot(kind='bar', ax=ax1, color=COLOR_PRIMARY)
        ax1.set_title("Avg Score per Subject", fontsize=10, fontweight='bold')
        ax1.set_ylim(0, 100)

        # 2. Pie Chart: Quiz Distribution
        ax2 = fig.add_subplot(122)
        df['subject'].value_counts().plot(kind='pie', ax=ax2, autopct='%1.1f%%', colors=[COLOR_PRIMARY, COLOR_SUCCESS, COLOR_ACCENT])
        ax2.set_title("Subject Distribution", fontsize=10, fontweight='bold')
        ax2.set_ylabel("")

        canvas_frame = tk.Frame(self.container, bg=COLOR_CARD, highlightthickness=1, highlightbackground="#D1D9E6")
        canvas_frame.pack(fill="x", pady=10)
        canvas = FigureCanvasTkAgg(fig, master=canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=5)

        # Log Table
        cols = ("Student", "Topic", "Percentage", "Date")
        tree = ttk.Treeview(self.container, columns=cols, show="headings", height=8)
        for c in cols: 
            tree.heading(c, text=c)
            tree.column(c, width=150, anchor="center")
        for _, r in df.sort_values(by="id", ascending=False).iterrows():
            tree.insert("", "end", values=(r['name'], r['subject'], f"{r['percentage']}%", r['date']))
        tree.pack(fill="both", expand=True, pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartTutor(root)
    root.mainloop()

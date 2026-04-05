import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import sqlite3
import time
import threading
import random
from datetime import datetime

# Settings
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Colors
SA_GREEN = "#007749"
SA_GOLD = "#FFB81C"
SA_RED = "#DE3831"
SA_BLUE = "#002B7F"

# Database
conn = sqlite3.connect('voting_system.db')
c = conn.cursor()

# Tables
c.execute('''CREATE TABLE IF NOT EXISTS voters (
    id TEXT PRIMARY KEY, name TEXT, region TEXT,
    voted_national INTEGER DEFAULT 0, voted_regional INTEGER DEFAULT 0
)''')
c.execute('CREATE TABLE IF NOT EXISTS national_votes (party TEXT PRIMARY KEY, votes INTEGER DEFAULT 0)')
conn.commit()

# Sample data
for id_, name, region in [
    ("ID123", "Thabo Mokoena", "Gauteng"),
    ("ID456", "Zodwa Nkosi", "KwaZulu-Natal"),
    ("ID789", "Lerato Botha", "Western Cape"),
    ("ID999", "John Doe", "Limpopo")
]:
    c.execute('INSERT OR IGNORE INTO voters VALUES (?,?,?,0,0)',
              (id_, name, region))

parties = ["ANC", "DA", "EFF", "IFP", "MK Party", "ActionSA"]
for p in parties:
    c.execute('INSERT OR IGNORE INTO national_votes VALUES (?,0)', (p,))
conn.commit()


class VotingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("IEC South Africa • Election 2029")
        self.geometry("1280x800")

        self.current_voter = None
        self.region = None
        self.vn = self.vr = False

        # Secret admin access: Ctrl+Shift+A
        self.bind_all("<Control-Shift-a>", lambda e: self.admin_login())

        self.build_ui()
        self.welcome_screen()

    def build_ui(self):
        # Header
        header = ctk.CTkFrame(
            self, height=90, corner_radius=0, fg_color=SA_BLUE)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="South Africa", font=ctk.CTkFont(
            size=50)).pack(side="left", padx=20)
        ctk.CTkLabel(header, text="INDEPENDENT ELECTORAL COMMISSION",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(side="left", padx=10)

        self.clock = ctk.CTkLabel(header, text="", font=ctk.CTkFont(size=18))
        self.clock.pack(side="right", padx=20)
        self.after(1000, self.update_clock)

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=60, pady=40)

    def update_clock(self):
        self.clock.configure(
            text=datetime.now().strftime("%d %B %Y • %H:%M:%S"))
        self.after(1000, self.update_clock)

    def clear(self):
        for w in self.content.winfo_children():
            w.destroy()

    def welcome_screen(self):
        self.clear()
        ctk.CTkLabel(self.content, text="Your Vote.\nYour Voice.\nYour Future.",
                     font=ctk.CTkFont(size=70, weight="bold"), text_color=SA_GOLD).pack(pady=120)

        entry = ctk.CTkEntry(self.content, placeholder_text="Enter ID: ID123 • ID456 • ID789 • ID999",
                             width=600, height=70, font=ctk.CTkFont(size=26))
        entry.pack(pady=30)
        entry.focus()

        def start():
            uid = entry.get().strip().upper()
            if uid in ["ID123", "ID456", "ID789", "ID999"]:
                c.execute("SELECT region FROM voters WHERE id=?", (uid,))
                self.region = c.fetchone()[0]
                self.current_voter = uid
                self.biometric()
            else:
                messagebox.showerror(
                    "Error", "Use: ID123, ID456, ID789 or ID999")

        ctk.CTkButton(self.content, text="BEGIN VOTING", width=600, height=80,
                      font=ctk.CTkFont(size=36, weight="bold"), fg_color=SA_GREEN,
                      command=start).pack(pady=40)
        entry.bind("<Return>", lambda e: start())

    def biometric(self):
        self.clear()
        ctk.CTkLabel(self.content, text="BIOMETRIC VERIFICATION",
                     font=ctk.CTkFont(size=48, weight="bold"), text_color=SA_GOLD).pack(pady=80)
        ctk.CTkLabel(self.content, text="Place finger on scanner",
                     font=ctk.CTkFont(size=28)).pack(pady=20)

        canvas = tk.Canvas(self.content, width=340, height=340, bg="#0e0e1a" if ctk.get_appearance_mode(
        ) == "Dark" else "#f0f0f0", highlightthickness=0)
        canvas.pack(pady=40)
        finger = canvas.create_oval(
            120, 120, 220, 220, outline=SA_GREEN, width=12)

        prog = ctk.CTkProgressBar(
            self.content, width=700, height=40, progress_color=SA_GOLD)
        prog.pack(pady=30)
        prog.set(0)

        # BIG RED SKIP BUTTON - IMPOSSIBLE TO MISS
        ctk.CTkButton(self.content,
                      text="SKIP BIOMETRIC\n(TEST MODE)",
                      width=600, height=120,
                      font=ctk.CTkFont(size=32, weight="bold"),
                      fg_color="#e74c3c", hover_color="#c0392b",
                      text_color="white",
                      command=self.election_menu).pack(pady=60)

        def scan():
            for i in range(101):
                time.sleep(0.03)
                prog.set(i/100)
                if i % 15 == 0:
                    canvas.create_oval(100, 100, 240, 240,
                                       outline=SA_GREEN, width=6, dash=(12, 8))
                self.update_idletasks()
            self.election_menu()

        threading.Thread(target=scan, daemon=True).start()

    def election_menu(self):
        self.clear()
        ctk.CTkLabel(self.content, text="CHOOSE ELECTION",
                     font=ctk.CTkFont(size=50, weight="bold")).pack(pady=100)

        if not self.vn:
            ctk.CTkButton(self.content, text="NATIONAL ELECTION", width=700, height=120,
                          font=ctk.CTkFont(size=36), fg_color=SA_BLUE,
                          command=lambda: self.vote("national")).pack(pady=30)
        if not self.vr:
            ctk.CTkButton(self.content, text=f"{self.region.upper()} PROVINCIAL", width=700, height=120,
                          font=ctk.CTkFont(size=36), fg_color=SA_RED,
                          command=lambda: self.vote("provincial")).pack(pady=30)

    def vote(self, typ):
        if typ == "national":
            party = random.choice(["ANC", "DA", "EFF"])
            c.execute(
                "UPDATE national_votes SET votes = votes + 1 WHERE party = ?", (party,))
        self.vn = self.vr = True
        conn.commit()
        self.thank_you()

    def thank_you(self):
        self.clear()
        ctk.CTkLabel(self.content, text="VOTE RECORDED!", font=ctk.CTkFont(size=90, weight="bold"),
                     text_color=SA_GREEN).pack(pady=150)
        ctk.CTkLabel(self.content, text="Thank you for voting!",
                     font=ctk.CTkFont(size=40)).pack(pady=30)

        for _ in range(160):
            col = random.choice([SA_GOLD, SA_GREEN, SA_RED, SA_BLUE, "white"])
            s = ctk.CTkLabel(self.content, text="Star",
                             font=("Arial", 40), text_color=col)
            s.place(x=random.randint(100, 1100), y=random.randint(100, 600))
            self.after(5000, s.destroy)

        self.after(5000, self.welcome_screen)

    # ADMIN LOGIN
    def admin_login(self):
        win = ctk.CTkToplevel(self)
        win.title("Admin Login")
        win.geometry("400x300")
        win.transient(self)
        win.grab_set()

        ctk.CTkLabel(win, text="ADMIN ACCESS", font=ctk.CTkFont(
            size=32, weight="bold")).pack(pady=50)

        pw = ctk.CTkEntry(win, placeholder_text="Password", show="*",
                          width=300, height=50, font=ctk.CTkFont(size=20))
        pw.pack(pady=20)
        pw.focus()

        def check():
            if pw.get() == "admin123":
                win.destroy()
                self.admin_panel()
            else:
                messagebox.showerror("Denied", "Wrong password")

        ctk.CTkButton(win, text="LOGIN", width=300, height=60, fg_color=SA_GREEN,
                      font=ctk.CTkFont(size=20, weight="bold"), command=check).pack(pady=20)
        pw.bind("<Return>", lambda e: check())

    def admin_panel(self):
        self.clear()
        ctk.CTkLabel(self.content, text="LIVE RESULTS", font=ctk.CTkFont(
            size=60, weight="bold"), text_color=SA_GOLD).pack(pady=60)

        c.execute("SELECT party, votes FROM national_votes ORDER BY votes DESC")
        for party, votes in c.fetchall():
            frame = ctk.CTkFrame(self.content)
            frame.pack(fill="x", pady=10, padx=200)
            ctk.CTkLabel(frame, text=party, font=ctk.CTkFont(
                size=36, weight="bold"), width=300, anchor="w").pack(side="left", padx=20)
            ctk.CTkLabel(frame, text=f"{votes} votes", font=ctk.CTkFont(
                size=36), width=200, anchor="e").pack(side="right", padx=20)

        ctk.CTkButton(self.content, text="BACK", width=400, height=80, fg_color=SA_RED,
                      font=ctk.CTkFont(size=28, weight="bold"), command=self.welcome_screen).pack(pady=80)


if __name__ == "__main__":
    app = VotingApp()
    app.mainloop()
    conn.close()

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import sqlite3
import time
import threading
import random
from datetime import datetime
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# South Africa colors
SA_GREEN = "#007749"
SA_GOLD = "#FFB81C"
SA_RED = "#DE3831"
SA_BLUE = "#002B7F"
SA_BLACK = "#000000"
SA_WHITE = "#FFFFFF"

conn = sqlite3.connect('voting_system.db')
cursor = conn.cursor()

# === DATABASE SETUP (same as before) ===
cursor.execute('''CREATE TABLE IF NOT EXISTS voters (
    id TEXT PRIMARY KEY, name TEXT, is_citizen BOOLEAN, is_registered BOOLEAN,
    region TEXT, voted_national BOOLEAN DEFAULT 0, voted_regional BOOLEAN DEFAULT 0
)''')
cursor.execute(
    '''CREATE TABLE IF NOT EXISTS national_votes (candidate TEXT PRIMARY KEY, votes INTEGER DEFAULT 0)''')
cursor.execute('''CREATE TABLE IF NOT EXISTS regional_votes (region TEXT, candidate TEXT, votes INTEGER DEFAULT 0, PRIMARY KEY (region, candidate))''')
conn.commit()

# Sample data
sample_voters = [('ID123', 'Thabo Mokoena', 1, 1, 'Gauteng'), ('ID456', 'Zodwa Nkosi', 1, 1, 'KwaZulu-Natal'),
                 ('ID789', 'Lerato Botha', 1, 1, 'Western Cape'), ('ID999', 'John Doe', 1, 1, 'Limpopo')]
for v in sample_voters:
    cursor.execute(
        'INSERT OR IGNORE INTO voters VALUES (?,?,?,?,?,?,?)', v + (0, 0))

national_candidates = {"1": "ANC", "2": "DA",
                       "3": "EFF", "4": "IFP", "5": "Freedom Front +"}
for c in national_candidates.values():
    cursor.execute(
        'INSERT OR IGNORE INTO national_votes (candidate) VALUES (?)', (c,))

regions = ["Gauteng", "KwaZulu-Natal", "Western Cape", "Eastern Cape",
           "Limpopo", "Mpumalanga", "North West", "Free State", "Northern Cape"]
regional_candidates = {r: {"1": f"{r} Candidate A",
                           "2": f"{r} Candidate B"} for r in regions}
for r, cands in regional_candidates.items():
    for c in cands.values():
        cursor.execute(
            'INSERT OR IGNORE INTO regional_votes (region, candidate) VALUES (?,?)', (r, c))
conn.commit()


class ModernVotingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("South Africa General Election 2029")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        self.configure(fg_color=("#0e0e1a", "#f0f0f0"))

        self.current_voter = None
        self.region = None
        self.vn = self.vr = False

        # Header Frame
        self.header = ctk.CTkFrame(
            self, height=100, corner_radius=0, fg_color=(SA_BLUE, "#1e1e2e"))
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        # SA Flag Animation
        self.flag_label = ctk.CTkLabel(
            self.header, text="🇿🇦", font=ctk.CTkFont(size=60))
        self.flag_label.pack(side="left", padx=30)

        title = ctk.CTkLabel(self.header, text="INDEPENDENT ELECTORAL COMMISSION",
                             font=ctk.CTkFont(size=28, weight="bold", family="Segoe UI"))
        title.pack(side="left", padx=20)

        self.clock = ctk.CTkLabel(
            self.header, text="", font=ctk.CTkFont(size=20))
        self.clock.pack(side="right", padx=30)
        self.update_clock()

        # Mode switch
        self.switch = ctk.CTkSwitch(
            self.header, text="☀️", command=self.toggle_mode)
        self.switch.pack(side="right", padx=20)
        self.switch.select() if ctk.get_appearance_mode() == "Light" else None

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=40, pady=30)

        self.show_welcome()

    def update_clock(self):
        now = datetime.now().strftime("%A, %d %B %Y • %H:%M:%S")
        self.clock.configure(text=now)
        self.after(1000, self.update_clock)

    def toggle_mode(self):
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("dark")

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # Removed play_sound method – no dependency needed

    def show_welcome(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Your Vote.\nYour Voice.\nYour Future.",
                     font=ctk.CTkFont(size=56, weight="bold"), text_color=SA_GOLD).pack(pady=80)

        quote = ctk.CTkLabel(self.content, text="“Democracy is the government of the people, by the people, for the people”",
                             font=ctk.CTkFont(size=22, slant="italic"), text_color="#888")
        quote.pack(pady=20)

        entry = ctk.CTkEntry(self.content, placeholder_text="Enter your 13-digit South African ID number",
                             width=500, height=70, font=ctk.CTkFont(size=22))
        entry.pack(pady=40)
        entry.focus()

        def start():
            id_num = entry.get().strip()
            if self.validate_sa_id(id_num):
                self.verify_voter(id_num)
            else:
                messagebox.showerror(
                    "Invalid ID", "Please enter a valid 13-digit South African ID number")

        btn = ctk.CTkButton(self.content, text="BEGIN SECURE VOTING →", height=80, width=500,
                            font=ctk.CTkFont(size=28, weight="bold"), fg_color=SA_GREEN, hover_color="#005a32",
                            command=start)
        btn.pack(pady=30)
        entry.bind("<Return>", lambda e: start())

    def validate_sa_id(self, id_num):
        if len(id_num) != 13 or not id_num.isdigit():
            return False
        # Simple Luhn check
        total = 0
        for i, digit in enumerate(reversed(id_num)):
            d = int(digit)
            if i % 2 == 1:
                d *= 2
                if d > 9:
                    d -= 9
            total += d
        return total % 10 == 0

    def verify_voter(self, voter_id):
        cursor.execute(
            'SELECT region, voted_national, voted_regional FROM voters WHERE id = ?', (voter_id,))
        result = cursor.fetchone()
        if not result:
            messagebox.showerror(
                "Not Registered", "This ID is not registered to vote.")
            return
        self.region, vn, vr = result
        self.vn, self.vr = bool(vn), bool(vr)
        self.current_voter = voter_id
        self.biometric_scan()

    def biometric_scan(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="BIOMETRIC VERIFICATION",
                     font=ctk.CTkFont(size=40, weight="bold")).pack(pady=60)
        ctk.CTkLabel(self.content, text="Place your finger on the scanner",
                     font=ctk.CTkFont(size=28)).pack(pady=30)

        canvas = tk.Canvas(self.content, width=300, height=300,
                           bg=self.content.cget("fg_color"), highlightthickness=0)
        canvas.pack(pady=40)
        self.fingerprint = canvas.create_oval(
            100, 100, 200, 200, outline=SA_GREEN, width=8)
        self.ripple = None

        progress = ctk.CTkProgressBar(
            self.content, width=600, height=30, progress_color=SA_GOLD)
        progress.pack(pady=40)
        progress.set(0)

        def ripple_effect():
            for i in range(10):
                self.ripple = canvas.create_oval(
                    80, 80, 220, 220, outline=SA_GREEN, width=4, dash=(10, 10))
                canvas.coords(self.fingerprint, 90, 90, 210, 210)
                time.sleep(0.2)
                canvas.delete(self.ripple)
                canvas.coords(self.fingerprint, 100, 100, 200, 200)

        def scan():
            for i in range(101):
                time.sleep(0.04)
                progress.set(i/100)
                if i % 20 == 0:
                    threading.Thread(target=ripple_effect, daemon=True).start()
                self.update_idletasks()
            # Removed sound call
            self.choose_election()

        threading.Thread(target=scan, daemon=True).start()

    def choose_election(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="SELECT ELECTION TYPE",
                     font=ctk.CTkFont(size=44, weight="bold")).pack(pady=80)

        if not self.vn:
            ctk.CTkButton(self.content, text="NATIONAL ELECTION", width=600, height=120,
                          font=ctk.CTkFont(size=32), fg_color=SA_BLUE,
                          command=lambda: self.vote_screen("national")).pack(pady=30)

        if not self.vr:
            ctk.CTkButton(self.content, text=f"{self.region.upper()} PROVINCIAL", width=600, height=120,
                          font=ctk.CTkFont(size=32), fg_color=SA_RED,
                          command=lambda: self.vote_screen("regional")).pack(pady=30)

        if self.vn and self.vr:
            messagebox.showinfo(
                "Complete", "You have completed voting in both elections!")
            self.show_welcome()

    def vote_screen(self, etype):
        self.clear_content()
        title = f"NATIONAL ELECTION" if etype == "national" else f"{self.region.upper()} PROVINCIAL"
        ctk.CTkLabel(self.content, text=title, font=ctk.CTkFont(
            size=48, weight="bold")).pack(pady=60)

        candidates = national_candidates if etype == "national" else regional_candidates[
            self.region]
        for name in candidates.values():
            btn = ctk.CTkButton(self.content, text=name, height=100, width=800,
                                font=ctk.CTkFont(size=32, weight="bold"),
                                fg_color="#1e1e2e" if ctk.get_appearance_mode() == "Dark" else "#e0e0e0",
                                hover_color=SA_GOLD,
                                command=lambda n=name: self.confirm_vote(etype, n))
            btn.pack(pady=15)

    def confirm_vote(self, etype, candidate):
        if messagebox.askyesno("Confirm", f"Cast your vote for:\n\n{candidate}\n\nThis action cannot be undone."):
            # Record vote
            if etype == "national":
                cursor.execute(
                    'UPDATE national_votes SET votes = votes + 1 WHERE candidate = ?', (candidate,))
                cursor.execute(
                    'UPDATE voters SET voted_national = 1 WHERE id = ?', (self.current_voter,))
                self.vn = True
            else:
                cursor.execute('UPDATE regional_votes SET votes = votes + 1 WHERE region = ? AND candidate = ?',
                               (self.region, candidate))
                cursor.execute(
                    'UPDATE voters SET voted_regional = 1 WHERE id = ?', (self.current_voter,))
                self.vr = True
            conn.commit()
            # Removed sound call
            self.thank_you()

    def thank_you(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="VOTE RECORDED", font=ctk.CTkFont(
            size=72, weight="bold"), text_color=SA_GREEN).pack(pady=120)
        ctk.CTkLabel(self.content, text="Thank you for participating in democracy",
                     font=ctk.CTkFont(size=36)).pack(pady=40)
        ctk.CTkLabel(self.content, text="Your voice has been heard",
                     font=ctk.CTkFont(size=28)).pack(pady=20)

        # Confetti
        for _ in range(100):
            color = random.choice(
                [SA_GOLD, SA_GREEN, SA_RED, SA_BLUE, SA_BLACK, SA_WHITE])
            star = ctk.CTkLabel(self.content, text="◆",
                                font=("Arial", 30), text_color=color)
            star.place(x=random.randint(0, 1100), y=random.randint(0, 700))
            self.after(4000, star.destroy)

        # Removed sound call
        self.after(5000, self.choose_election if not (
            self.vn and self.vr) else self.show_welcome)


if __name__ == "__main__":
    # Removed sounds folder creation
    app = ModernVotingApp()
    app.mainloop()

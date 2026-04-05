import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import sqlite3
import time
import threading
import random
from datetime import datetime

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

SA_GREEN = "#007749"
SA_GOLD = "#FFB81C"
SA_RED = "#DE3831"
SA_BLUE = "#002B7F"

# Database (super simple)
conn = sqlite3.connect('voting.db')
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS voters (id TEXT PRIMARY KEY, region TEXT, vn INTEGER DEFAULT 0, vr INTEGER DEFAULT 0)')
c.execute('INSERT OR IGNORE INTO voters VALUES (?,?,0,0)',
          ('1234567890987', 'Gauteng'))
c.execute('INSERT OR IGNORE INTO voters VALUES (?,?,0,0)',
          ('ID456', 'KwaZulu-Natal'))
conn.commit()


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("IEC Voting System")
        self.geometry("1000x700")
        self.current_voter = None
        self.region = None
        self.vn = False
        self.vr = False

        ctk.CTkLabel(self, text="South Africa IEC Voting", font=(
            "Arial", 40, "bold"), text_color=SA_GOLD).pack(pady=80)

        entry = ctk.CTkEntry(self, placeholder_text="Enter ID: 1234567890987 or ID456",
                             width=500, height=60, font=("Arial", 20))
        entry.pack(pady=20)
        entry.focus()

        def start():
            id_in = entry.get().strip()
            if id_in in ["1234567890987", "ID456"]:
                c.execute("SELECT region FROM voters WHERE id=?", (id_in,))
                self.region = c.fetchone()[0]
                self.current_voter = id_in
                self.biometric()
            else:
                messagebox.showerror("Error", "Use 1234567890987 or ID456")

        ctk.CTkButton(self, text="START VOTING", width=500, height=70, font=("Arial", 28, "bold"),
                      fg_color=SA_GREEN, command=start).pack(pady=40)
        entry.bind("<Return>", lambda e: start())

    def biometric(self):
        for widget in self.winfo_children():
            widget.destroy()

        ctk.CTkLabel(self, text="BIOMETRIC VERIFICATION", font=(
            "Arial", 40, "bold"), text_color=SA_GOLD).pack(pady=80)
        ctk.CTkLabel(self, text="Place your finger on the scanner",
                     font=("Arial", 28)).pack(pady=20)

        canvas = tk.Canvas(self, width=300, height=300,
                           bg="#0e0e1a", highlightthickness=0)
        canvas.pack(pady=30)
        finger = canvas.create_oval(
            100, 100, 200, 200, outline=SA_GREEN, width=12)

        prog = ctk.CTkProgressBar(
            self, width=600, height=30, progress_color=SA_GOLD)
        prog.pack(pady=40)
        prog.set(0)

        # THIS BUTTON WILL ALWAYS APPEAR — IT'S CREATED FIRST
        ctk.CTkButton(self,
                      text="SKIP BIOMETRIC\n(TEST MODE)",
                      width=500, height=120,
                      font=("Arial", 32, "bold"),
                      fg_color="#c0392b",
                      hover_color="#e74c3c",
                      text_color="white",
                      command=self.election_menu).pack(pady=60)

        def scan_animation():
            for i in range(101):
                time.sleep(0.04)
                prog.set(i/100)
                if i % 20 == 0:
                    canvas.create_oval(
                        80, 80, 220, 220, outline=SA_GREEN, width=8, dash=(10, 5))
                self.update_idletasks()
            time.sleep(0.5)
            self.election_menu()

        threading.Thread(target=scan_animation, daemon=True).start()

    def election_menu(self):
        for widget in self.winfo_children():
            widget.destroy()

        ctk.CTkLabel(self, text="CHOOSE ELECTION", font=(
            "Arial", 44, "bold")).pack(pady=100)

        if not self.vn:
            ctk.CTkButton(self, text="NATIONAL ELECTION", width=600, height=100, font=("Arial", 32),
                          fg_color=SA_BLUE, command=lambda: self.vote("national")).pack(pady=30)

        if not self.vr:
            ctk.CTkButton(self, text=f"{self.region.upper()} PROVINCIAL", width=600, height=100, font=("Arial", 32),
                          fg_color=SA_RED, command=lambda: self.vote("provincial")).pack(pady=30)

    def vote(self, typ):
        for widget in self.winfo_children():
            widget.destroy()
        ctk.CTkLabel(self, text="Vote cast successfully!", font=(
            "Arial", 60, "bold"), text_color=SA_GREEN).pack(pady=200)
        if typ == "national":
            self.vn = True
        else:
            self.vr = True
        self.after(4000, self.election_menu)


if __name__ == "__main__":
    App().mainloop()
    conn.close()

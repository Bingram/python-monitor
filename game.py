import tkinter as tk
from tkinter import ttk
import psutil
from collections import deque
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json
import os

# Define the name of your save file
SAVE_FILE = "idle_miner_save.json"

class IdleMonitorGame:
    def __init__(self, root):
        self.root = root
        self.root.title("System Idle: Data Miner")
        self.root.geometry("450x750") 
        self.root.resizable(False, False)

        # INTERCEPT THE CLOSE BUTTON to trigger our save function
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        style = ttk.Style()
        if 'clam' in style.theme_names():
            style.theme_use('clam')

        # ==========================================
        # Game State Variables (Defaults)
        # ==========================================
        self.data_packets = 0
        self.multiplier = 1
        self.upgrade_cost = 500

        # LOAD SAVED DATA (Overwrites defaults if a save exists)
        self.load_game()

        # ==========================================
        # 1. CPU Graph Section
        # ==========================================
        self.cpu_label = ttk.Label(root, text="CPU Usage: 0%")
        self.cpu_label.pack(pady=(10, 2))
        
        self.cpu_data = deque([0] * 60, maxlen=60)
        self.fig_cpu = Figure(figsize=(4.5, 2.0), dpi=100)
        self.ax_cpu = self.fig_cpu.add_subplot(111)
        self.ax_cpu.set_ylim(0, 100)
        self.ax_cpu.set_xlim(0, 59)
        self.ax_cpu.set_xticks([])
        self.ax_cpu.margins(0)
        self.ax_cpu.grid(True, linestyle='--', alpha=0.6)
        
        self.line_cpu, = self.ax_cpu.plot(self.cpu_data, color='red', linewidth=2)
        self.canvas_cpu = FigureCanvasTkAgg(self.fig_cpu, master=root)
        self.canvas_cpu.get_tk_widget().pack()

        # ==========================================
        # 2. THE GAME DASHBOARD
        # ==========================================
        self.game_frame = ttk.LabelFrame(root, text=" Idle Miner Stats ")
        self.game_frame.pack(pady=15, fill="x", padx=20)

        # Uses the loaded data_packets
        self.score_label = ttk.Label(self.game_frame, text=f"Data Packets: {self.data_packets:,}", font=("Helvetica", 12, "bold"))
        self.score_label.pack(pady=(10, 5))

        self.rate_label = ttk.Label(self.game_frame, text="Mining Rate: 0 / sec")
        self.rate_label.pack(pady=0)

        # Uses the loaded upgrade_cost
        self.upgrade_btn = ttk.Button(
            self.game_frame, 
            text=f"Buy Overclock (Cost: {self.upgrade_cost:,})", 
            command=self.buy_upgrade
        )
        self.upgrade_btn.pack(pady=(10, 10))

        # ==========================================
        # 3. Memory Section
        # ==========================================
        self.mem_label = ttk.Label(root, text="Memory Usage: 0%")
        self.mem_label.pack(pady=(5, 2))
        self.mem_bar = ttk.Progressbar(root, orient="horizontal", length=350, mode="determinate")
        self.mem_bar.pack()

        # Kick off the update loop
        self.update_game_loop()

    # ==========================================
    # Save & Load Logic
    # ==========================================
    def load_game(self):
        """Loads game state from a JSON file if it exists."""
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, 'r') as file:
                    data = json.load(file)
                    # Use .get() so if a key is missing, it falls back to the default
                    self.data_packets = data.get("data_packets", 0)
                    self.multiplier = data.get("multiplier", 1)
                    self.upgrade_cost = data.get("upgrade_cost", 500)
            except Exception as e:
                print(f"Error loading save file: {e}. Starting fresh.")

    def save_game(self):
        """Saves current game state to a JSON file."""
        data = {
            "data_packets": self.data_packets,
            "multiplier": self.multiplier,
            "upgrade_cost": self.upgrade_cost
        }
        with open(SAVE_FILE, 'w') as file:
            json.dump(data, file, indent=4) # indent=4 makes the JSON readable

    def on_closing(self):
        """Triggered when the user clicks the X button to close the app."""
        self.save_game()
        self.root.destroy() # Now physically close the window

    # ==========================================
    # Core Game Engine
    # ==========================================
    def update_game_loop(self):
        cpu_usage = psutil.cpu_percent()
        mem = psutil.virtual_memory()

        # --- Game Logic ---
        earned_this_tick = int(cpu_usage * self.multiplier)
        self.data_packets += earned_this_tick

        # Update Game UI
        self.score_label.config(text=f"Data Packets: {self.data_packets:,}")
        self.rate_label.config(text=f"Mining Rate: {earned_this_tick} / sec (Multiplier: x{self.multiplier})")

        # Disable upgrade button if player can't afford it
        if self.data_packets >= self.upgrade_cost:
            self.upgrade_btn.state(['!disabled'])
        else:
            self.upgrade_btn.state(['disabled'])

        # --- Update CPU Graph ---
        self.cpu_label.config(text=f"CPU Usage: {cpu_usage}%")
        self.cpu_data.append(cpu_usage)
        self.line_cpu.set_ydata(self.cpu_data)
        self.canvas_cpu.draw()

        # --- Update Memory ---
        self.mem_label.config(text=f"Memory: {mem.percent}%")
        self.mem_bar['value'] = mem.percent

        self.root.after(1000, self.update_game_loop)

    def buy_upgrade(self):
        if self.data_packets >= self.upgrade_cost:
            self.data_packets -= self.upgrade_cost
            self.multiplier += 1
            self.upgrade_cost = int(self.upgrade_cost * 1.5)
            
            self.upgrade_btn.config(text=f"Buy Overclock (Cost: {self.upgrade_cost:,})")
            self.score_label.config(text=f"Data Packets: {self.data_packets:,}")

if __name__ == "__main__":
    root = tk.Tk()
    app = IdleMonitorGame(root)
    root.mainloop()

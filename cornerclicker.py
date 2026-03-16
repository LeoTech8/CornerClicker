import tkinter as tk
from tkinter import messagebox
import json
import os
import math
import time
from pathlib import Path

# ===== GAME VARIABLES =====
clicks = 0
lifetime_clicks = 0
prestige_points = 0
clicks_per_press = 1
clicks_per_second = 0
cps_cost = 50
transparent = False
autosave = True
save_game_counter = 0
is_collapsed = False

# Daily Reward Variables
last_claim_time = 0
login_streak = 0

# ===== SAVE LOCATION =====
home_dir = os.path.expanduser("~")
save_dir = os.path.join(home_dir, "CornerClicker/saves")
os.makedirs(save_dir, exist_ok=True)

save_file = os.path.join(save_dir, "clicks.json")
setting_file = os.path.join(save_dir, "settings.json")

# ===== SAVE/LOAD FUNCTIONS =====
def save_game():
    data = {
        "clicks": clicks,
        "lifetime_clicks": lifetime_clicks,
        "prestige_points": prestige_points,
        "clicks_per_press": clicks_per_press,
        "clicks_per_second": clicks_per_second,
        "cps_cost": cps_cost,
        "last_claim_time": last_claim_time,
        "login_streak": login_streak
    }
    with open(save_file, "w") as f:
        json.dump(data, f)

def load_game():
    global clicks, lifetime_clicks, prestige_points, clicks_per_press, clicks_per_second, cps_cost, last_claim_time, login_streak
    if os.path.exists(save_file):
        with open(save_file) as f:
            data = json.load(f)
            clicks = data.get("clicks", 0)
            lifetime_clicks = data.get("lifetime_clicks", 0)
            prestige_points = data.get("prestige_points", 0)
            clicks_per_press = data.get("clicks_per_press", 1)
            clicks_per_second = data.get("clicks_per_second", 0)
            cps_cost = data.get("cps_cost", 50)
            last_claim_time = data.get("last_claim_time", 0)
            login_streak = data.get("login_streak", 0)

def save_setting():
    with open(setting_file, "w") as f:
        json.dump({"transparent": transparent, "autosave": autosave}, f)

def load_setting():
    global transparent, autosave
    if os.path.exists(setting_file):
        with open(setting_file) as f:
            data = json.load(f)
            transparent = data.get("transparent", False)
            autosave = data.get("autosave", True)

# ===== UI COMMANDS =====
def toggle_compact():
    global is_collapsed
    widgets_to_hide = [prestige_label, lifetime_label, bar_label, canvas, timer_label, cps_button]
    
    if not is_collapsed:
        for widget in widgets_to_hide:
            widget.pack_forget()
        root.geometry(f"180x110") # Compact height
        hide_btn.config(text="Show More")
        is_collapsed = True
    else:
        # Re-pack in specific order
        clicks_label.pack(pady=(5, 0))
        prestige_label.pack()
        lifetime_label.pack()
        bar_label.pack()
        canvas.pack(pady=2)
        timer_label.pack()
        click_btn.pack(pady=2)
        cps_button.pack(pady=2)
        hide_btn.pack(pady=2)
        root.geometry(f"180x280") # Full height
        hide_btn.config(text="Hide UI")
        is_collapsed = False

def toggle_transparent():
    global transparent
    transparent = not transparent
    root.attributes("-alpha", 0.7 if transparent else 1.0)
    save_setting()

def toggle_autosave():
    global autosave
    autosave = not autosave
    messagebox.showinfo("Autosave", f"Autosave is now {'ON' if autosave else 'OFF'}")
    save_setting()

# ===== GAME LOGIC =====
def claim_daily_reward(auto=False):
    global clicks, last_claim_time, login_streak
    current_time = time.time()
    elapsed = current_time - last_claim_time
    if elapsed >= 86400:
        login_streak = login_streak + 1 if elapsed < 172800 else 1
        reward = int(1000 * min(1 + (login_streak - 1) * 0.2, 5.0))
        clicks += reward
        last_claim_time = current_time
        save_game()
        messagebox.showinfo("Daily Reward", f"Claimed {reward} Clicks!\nStreak: {login_streak} Days")
    elif not auto:
        messagebox.showinfo("Daily Reward", "Not ready yet!")

def ascend():
    global clicks, clicks_per_second, cps_cost, prestige_points, lifetime_clicks
    potential = math.floor(math.sqrt(lifetime_clicks / 10000))
    if potential > prestige_points:
        if messagebox.askyesno("Ascension", f"Ascend for {potential - prestige_points} points?"):
            prestige_points = potential
            clicks, clicks_per_second, cps_cost = 0, 0, 50
            update_display()
            save_game()
    else:
        needed = ((prestige_points + 1)**2) * 10000
        messagebox.showinfo("Not Ready", f"Need {int(needed - lifetime_clicks)} more clicks.")

def click_button():
    global clicks, lifetime_clicks
    clicks += clicks_per_press
    lifetime_clicks += clicks_per_press
    update_display()

def buy_cps():
    global clicks, clicks_per_second, cps_cost
    if clicks >= cps_cost:
        clicks -= cps_cost
        clicks_per_second += 1
        cps_cost = int(cps_cost * 1.5)
        update_display()
    else:
        messagebox.showinfo("Not enough clicks", f"You need more clicks!")

def update_display():
    clicks_label.config(text=f"Clicks: {int(clicks)}")
    cps_button.config(text=f"Buy CPS ({clicks_per_second})\nCost: {cps_cost}")
    prestige_label.config(text=f"Prestige Lvl: {prestige_points} (+{prestige_points}%)")
    lifetime_label.config(text=f"Lifetime Total: {int(lifetime_clicks)}")
    
    # Progress Bar
    next_lvl = prestige_points + 1
    curr_thresh = (prestige_points ** 2) * 10000
    next_thresh = (next_lvl ** 2) * 10000
    progress = (lifetime_clicks - curr_thresh) / (next_thresh - curr_thresh)
    progress = max(0, min(1, progress))
    canvas.coords(bar, 2, 2, 2 + (156 * progress), 13)
    
    # Timer
    rem = 86400 - (time.time() - last_claim_time)
    if rem <= 0:
        timer_label.config(text="Daily Ready!", fg="green")
    else:
        timer_label.config(text=f"Next Daily: {int(rem//3600):02d}:{int((rem%3600)//60):02d}:{int(rem%60):02d}", fg="gray")

def cps_loop():
    global clicks, lifetime_clicks, save_game_counter
    gain = clicks_per_second * (1 + prestige_points * 0.01)
    clicks += gain
    lifetime_clicks += gain
    update_display()
    save_game_counter += 1
    if save_game_counter >= 10 and autosave:
        save_game()
        save_game_counter = 0
    root.after(1000, cps_loop)
    
def quit_game():
    root.destroy
    save_game()
    save_setting()
    quit()

# ===== UI SETUP =====
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
load_setting(); load_game()
root.attributes("-alpha", 0.7 if transparent else 1.0)
root.geometry(f"180x280+{root.winfo_screenwidth()-190}+{root.winfo_screenheight()-350}")

# Menu
menubar = tk.Menu(root)
root.config(menu=menubar)
game_m = tk.Menu(menubar, tearoff=0)
game_m.add_command(label="Ascend", command=ascend)
game_m.add_command(label="Daily", command=claim_daily_reward)
game_m.add_separator(); game_m.add_command(label="Quit", command=root.destroy)
sett_m = tk.Menu(menubar, tearoff=0)
sett_m.add_command(label="Transparency", command=toggle_transparent)
sett_m.add_command(label="Autosave", command=toggle_autosave)
menubar.add_cascade(label="Menu", menu=game_m)
menubar.add_cascade(label="Settings", menu=sett_m)

# Widgets (Separated from .pack() to avoid AttributeError)
tk.Label(root, text="Corner Clicker", font=("Arial", 10, "bold")).pack()

clicks_label = tk.Label(root, text="Clicks: 0", font=("Arial", 12, "bold"))
clicks_label.pack(pady=(5, 0))

prestige_label = tk.Label(root, text="Lvl: 0", font=("Arial", 8, "bold"), fg="#c5a000")
prestige_label.pack()

lifetime_label = tk.Label(root, text="Total: 0", font=("Arial", 7), fg="gray")
lifetime_label.pack()

bar_label = tk.Label(root, text="Next Prestige Progress:", font=("Arial", 7))
bar_label.pack()

canvas = tk.Canvas(root, width=160, height=15, bg="white", highlightthickness=1)
canvas.pack(pady=2)
bar = canvas.create_rectangle(2, 2, 2, 13, fill="#c5a000", outline="")

timer_label = tk.Label(root, text="Daily: 00:00:00", font=("Arial", 8))
timer_label.pack()

click_btn = tk.Button(root, text="Click", width=15, height=1, command=click_button)
click_btn.pack(pady=2)

cps_button = tk.Button(root, text="Buy CPS", width=15, command=buy_cps)
cps_button.pack(pady=2)

hide_btn = tk.Button(root, text="Hide UI", width=15, command=toggle_compact)
hide_btn.pack(pady=2)

# Drag Logic
def move_start(e): root.x, root.y = e.x, e.y
def move_do(e): root.geometry(f"+{root.winfo_pointerx()-root.x}+{root.winfo_pointery()-root.y}")
root.bind("<Button-1>", move_start); root.bind("<B1-Motion>", move_do)

claim_daily_reward(auto=True)
cps_loop()
root.mainloop()

#This version of the game is open source, and will NOT have leaderboard functions (Not giving you the password)
print("This version of the game is open source, and will NOT have leaderboard functions (Not giving you the password)")
print("To get the online version, download it from the releases page")
import time
start_time = time.time()
print("Version 0.4...")
print("Importing...")
import tkinter as tk
from tkinter import messagebox
from tkinter import simpledialog
import json
import os
import math
from pathlib import Path
import threading
import requests


# ===== GAME VARIABLES =====
print("Setting up varibles...")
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
paused = True  # Track the state

#Leaderboard Varibles
player_name = "Player"
PRIVATE_CODE = "GET_THE_RELEASE"
PUBLIC_CODE = "GET_THE_RELEASE"

# Daily Reward Variables
last_claim_time = 0
login_streak = 0

# ===== SAVE LOCATION =====
home_dir = os.path.expanduser("~")
save_dir = os.path.join(home_dir, "CornerClicker/saves")
music_dir = os.path.join(home_dir, "CornerClicker/music")
os.makedirs(save_dir, exist_ok=True)

save_file = os.path.join(save_dir, "clicks.json")
setting_file = os.path.join(save_dir, "settings.json")
song1 = os.path.join(music_dir, "song1.mp3")
song2 = os.path.join(music_dir, "song2.mp3")
song3 = os.path.join(music_dir, "song3.mp3")

#Music

# ===== SAVE/LOAD FUNCTIONS =====

def upload_score():
    """Uploads current lifetime clicks to the Dreamlo server."""
    if not player_name or player_name == "Player":
        print("Upload bypassed: Default name or empty.")
        return

    # Ensure score is a whole number for the API
    score = int(lifetime_clicks)
    url = f"http://dreamlo.com/lb/{PRIVATE_CODE}/add/{player_name}/{score}"
    
    def target():
        try:
            response = requests.get(url, timeout=5)
            print(f"Cloud Save Status: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Upload failed: {e}")

    threading.Thread(target=target, daemon=True).start()
        
def save_game():
    print("Saving...")
    data = {
        "clicks": clicks,
        "lifetime_clicks": lifetime_clicks,
        "prestige_points": prestige_points,
        "clicks_per_press": clicks_per_press,
        "clicks_per_second": clicks_per_second,
        "cps_cost": cps_cost,
        "last_claim_time": last_claim_time,
        "login_streak": login_streak,
        "player_name": player_name
    }
    with open(save_file, "w") as f:
        json.dump(data, f)
    print("Done!")
    upload_score()

def load_game():
    print("Loading...")
    global clicks, lifetime_clicks, prestige_points, clicks_per_press, clicks_per_second, cps_cost, last_claim_time, login_streak, player_name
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
            player_name = data.get("player_name")
    print("Done!")

def save_setting():
    print("Saving settings...")
    with open(setting_file, "w") as f:
        json.dump({"transparent": transparent, "autosave": autosave}, f)
    print("Done!")

def load_setting():
    print("Loading settings...")
    global transparent, autosave
    if os.path.exists(setting_file):
        with open(setting_file) as f:
            data = json.load(f)
            transparent = data.get("transparent", False)
            autosave = data.get("autosave", True)
    print("Done!")
    
def change_name():
    global player_name
    # Opens a standard pop-up box
    new_name = simpledialog.askstring("Name", "Enter your username (Will be diplayed online, do NOT use your real name):", parent=root)
    
    if new_name:
        # Replace spaces with underscores for the leaderboard compatibility
        response = requests.get(f"http://dreamlo.com/lb/NzCedlEh9EuD73qm5WDq9QhZof3L7lo0uJqYIER44N2Q/delete/{player_name}", timeout=5)
        player_name = new_name.strip().replace(" ", "_")
        save_game()
        messagebox.showinfo("Success", f"Name changed to: {player_name}")
        upload_score()
# ===== UI COMMANDS =====
def toggle_compact():
    print("DEBUG: Compact toggled")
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
    print("DEBUG: Transparent toggled")
    global transparent
    transparent = not transparent
    root.attributes("-alpha", 0.7 if transparent else 1.0)
    save_setting()

def toggle_autosave():
    print("DEBUG: Autosave toggled")
    global autosave
    autosave = not autosave
    messagebox.showinfo("Autosave", f"Autosave is now {'ON' if autosave else 'OFF'}")
    save_setting()
    
def test_server_connection():
    try:
        # We try to ping the public leaderboard
        response = requests.get(f"http://dreamlo.com/lb/{PUBLIC_CODE}/pipe", timeout=3)
        if response.status_code == 200:
            print("Successfully connected to the Leaderboard Server!")
        else:
            essagebox.showinfo("Connection Error", "Leaderboard server error")
    except:
        messagebox.showinfo("Connection Error", "Connection error to the leaderboard server")
        
def get_online_leaderboard():
    """Fetches and parses the top 10 scores from Dreamlo."""
    # FIXED: Added /lb/ to the URL
    url = f"http://dreamlo.com/lb/{PUBLIC_CODE}/pipe"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.text.strip().split("\n")
            scores = []
            for line in data:
                if "|" in line:
                    parts = line.split("|")
                    # parts[0] is name, parts[1] is score
                    scores.append({"name": parts[0], "score": parts[1]})
            return scores[:10]
    except Exception as e:
        print(f"Error fetching leaderboard: {e}")
    return []

def show_leaderboard():
    lb_win = tk.Toplevel(root)
    # 1. WINDOW SETUP
    lb_win.overrideredirect(True) 
    lb_win.attributes("-topmost", True)
    lb_win.configure(bg="#1e1e1e")

    # 2. POSITIONING (Fixed to ensure it appears on screen)
    root.update_idletasks() # Refresh main window coords
    main_x = root.winfo_x()
    main_y = root.winfo_y()
    lb_width = 200
    lb_height = 280
    
    # Position to the left, or to the right if there's no room on the left
    pos_x = main_x - lb_width - 10
    if pos_x < 0: pos_x = main_x + root.winfo_width() + 10
    
    lb_win.geometry(f"{lb_width}x{lb_height}+{pos_x}+{main_y}")

    # UI CONTAINER
    main_frame = tk.Frame(lb_win, bg="#1e1e1e", highlightbackground="#444", highlightthickness=1)
    main_frame.pack(fill="both", expand=True)

    # Title Bar
    title_bar = tk.Frame(main_frame, bg="#333")
    title_bar.pack(fill="x")
    tk.Label(title_bar, text="GLOBAL TOP 10", fg="white", bg="#333", font=("Arial", 8, "bold")).pack(side="left", padx=10)
    tk.Button(title_bar, text="✕", bg="#333", fg="gray", bd=0, command=lb_win.destroy, font=("Arial", 10)).pack(side="right", padx=5)

    content_frame = tk.Frame(main_frame, bg="#1e1e1e")
    content_frame.pack(fill="both", expand=True, padx=5, pady=5)

    loading_label = tk.Label(content_frame, text="Fetching scores...", bg="#1e1e1e", fg="gray", font=("Arial", 9, "italic"))
    loading_label.pack(pady=20)


    def fetch_and_populate():
        # This runs in a separate thread
        scores = get_online_leaderboard()
        # Update UI back in the main thread
        lb_win.after(0, lambda: update_ui(scores))

    def update_ui(scores):
        loading_label.destroy()
        if not scores:
            tk.Label(content_frame, text="Server Offline", bg="#1e1e1e", fg="#ff5555").pack(pady=20)
            return

        for i, entry in enumerate(scores, 1):
            name = entry['name']
            score_val = entry['score']
            is_me = (str(name) == str(player_name))
            
            row_bg = "#2c2c2c" if is_me else "#1e1e1e"
            text_color = "#f1c40f" if i == 1 else "white" # Gold for #1
            
            row = tk.Frame(content_frame, bg=row_bg)
            row.pack(fill="x", pady=1)
            
            tk.Label(row, text=f"{i}.", fg="gray", bg=row_bg, width=2).pack(side="left")
            tk.Label(row, text=name[:12], fg=text_color, bg=row_bg, anchor="w").pack(side="left", padx=5)
            tk.Label(row, text=score_val, fg="white", bg=row_bg, anchor="e").pack(side="right", padx=5)

    # Start the fetch thread
    threading.Thread(target=fetch_and_populate, daemon=True).start()
    
#def toggle_music():
    #global paused
    #if paused:
        #mixer.music.unpause()
        #paused = False
        #print("Music Resumed")
    #else:
        #mixer.music.pause()
        #paused = True
        #print("Music Paused")
        
#def change_song(new_selection):
    #global paused
    #song_path = os.path.join(music_dir, new_selection)
    
    #mixer.music.load(song_path)
    #mixer.music.play(-1) # Play on loop
    #paused = False
    #music_btn.config(text="Pause Music") # Update your play/pause button

        
    
def menu_save_option():
    save_game()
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
    print("DEBUG: Clicked")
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
        print("DEBUG: CPS Bought")
    else:
        messagebox.showinfo("Not enough clicks", f"You need more clicks!")
        print("DEBUG: Not enough cps to purchase")

def update_display():
    print("DEBUG: Update display")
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
    print("DEBUG: CPS Loop")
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
    print("Quiting game...")
    print("Destroying root...")
    root.destroy()
    save_game()
    save_setting()
    print("Quiting python...")
    quit()

# ===== UI SETUP =====
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
load_setting(); load_game()
root.attributes("-alpha", 0.7 if transparent else 1.0)
root.geometry(f"180x280+{root.winfo_screenwidth()-190}+{root.winfo_screenheight()-350}")

songs = [song1, song2, song3]
selected_song = tk.StringVar(root)
selected_song.set(songs[0]) # Default selection

# Menu
menubar = tk.Menu(root)
root.config(menu=menubar)
game_m = tk.Menu(menubar, tearoff=0)
game_m.add_command(label="Ascend", command=ascend)
game_m.add_command(label="Daily", command=claim_daily_reward)
game_m.add_command(label="Leaderboard", command=show_leaderboard)
#game_m.add_command(label="Lofi Menu (TEST)", command=lofi_menu )
game_m.add_separator()
game_m.add_command(label="Quit", command=quit_game)
sett_m = tk.Menu(menubar, tearoff=0)
sett_m.add_command(label="Save & Upload", command=menu_save_option)
sett_m.add_command(label="Transparency", command=toggle_transparent)
sett_m.add_command(label="Autosave", command=toggle_autosave)
game_m.add_separator();
sett_m.add_command(label="Change Username", command=change_name)
menubar.add_cascade(label="Menu", menu=game_m)
menubar.add_cascade(label="Settings", menu=sett_m)

# Widgets (Separated from .pack() to avoid AttributeError)
tk.Label(root, text="Corner Clicker", font=("Arial", 10, "bold")).pack()

clicks_label = tk.Label(root, text="Clicks: 0", font=("Arial", 12, "bold"))
clicks_label.pack(pady=(5, 0))

prestige_label = tk.Label(root, text="Lvl: 0", font=("Arial", 8, "bold"), fg="#c5a000")
prestige_label.pack()

lifetime_label = tk.Label(root, text="Total: 0", font=("Arial", 7), fg="white")
lifetime_label.pack()

bar_label = tk.Label(root, text="Next Prestige Progress:", font=("Arial", 7))
bar_label.pack()

canvas = tk.Canvas(root, width=160, height=15, bg="white", highlightthickness=1)
canvas.pack(pady=2)
bar = canvas.create_rectangle(2, 2, 2, 13, fill="#c5a000", outline="")

timer_label = tk.Label(root, text="Daily: 00:00:00", font=("Arial", 8), fg="white")
timer_label.pack()

click_btn = tk.Button(root, text="Click", width=15, height=1, command=click_button)
click_btn.pack(pady=2)

cps_button = tk.Button(root, text="Buy CPS", width=15, command=buy_cps)
cps_button.pack(pady=2)

hide_btn = tk.Button(root, text="Hide UI", width=15, command=toggle_compact)
hide_btn.pack(pady=2)

leadboard_btn = tk.Button(root, text="Show Leaderboard", width=15, command=show_leaderboard)
leadboard_btn.pack(pady=2)


# Drag Logic
def move_start(e): root.x, root.y = e.x, e.y
def move_do(e): root.geometry(f"+{root.winfo_pointerx()-root.x}+{root.winfo_pointery()-root.y}")
root.bind("<Button-1>", move_start); root.bind("<B1-Motion>", move_do)

loading_time = time.time() - start_time
print(f"Loading took {loading_time:.2f} seconds")
test_server_connection()

if player_name == "Player":
    change_name()

claim_daily_reward(auto=True)
cps_loop()
root.mainloop()



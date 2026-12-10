# git config mergetool.keepBackup false
# git config merge.tool uediff
# git config mergetool.uediff.cmd 'python "tool/launcher.py" "$LOCAL" "$REMOTE" "$MERGED"'
# git mergetool

import os
import subprocess
import sys
from pathlib import Path
import json
import platform
import configparser
import tkinter as tk
import threading

# Get the paths of the file being merged
local, remote, merged = (str(Path(p).resolve()) for p in sys.argv[1:4])
process = None

def get_installed_ue_versions():
    engines = {}
    system = platform.system()

    # 1. Check Epic Games Launcher Installations (LauncherInstalled.dat)
    if system == "Windows":
        dat_path = Path(
            r"C:\ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat"
        )
    elif system == "Darwin":  # macOS
        dat_path = Path(
            "/Users/Shared/Epic Games/Launcher/UnrealEngineLauncher/LauncherInstalled.dat"
        )
    else:
        dat_path = None

    if dat_path and dat_path.exists():
        try:
            with open(dat_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data.get("InstallationList", []):
                    app_name = item.get("AppName", "")
                    if app_name.startswith("UE_"):
                        version = app_name.replace("UE_", "")
                        engines[version] = item.get("InstallLocation")
        except Exception as e:
            print(f"Error reading LauncherInstalled.dat: {e}")

    # 2. Check Custom / Source Builds
    if system == "Windows":
        import winreg

        reg_path = r"SOFTWARE\Epic Games\Unreal Engine\Builds"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        engines[name] = value
                        i += 1
                    except OSError:
                        break
        except FileNotFoundError:
            pass  # No custom builds registered

    elif system in ("Darwin", "Linux"):
        if system == "Darwin":
            ini_path = (
                Path.home()
                / "Library/Application Support/Epic/UnrealEngine/Install.ini"
            )
        else:
            ini_path = Path.home() / ".config/Epic/UnrealEngine/Install.ini"

        if ini_path.exists():
            config = configparser.ConfigParser()
            config.read(ini_path)
            if "Installations" in config:
                for key, value in config["Installations"].items():
                    engines[key] = value

    return engines

def find_file_in_repo(ext: str):
    try :
        # Find the root directory of the current Git repository
        git_root = subprocess.check_output(
            ["git",
            "-c", 
            "core.quotePath=false", 
            "-C", 
            ".", 
            "rev-parse", ""
            "--show-toplevel"
            ], encoding="utf-8", text=True
        ).strip()

        SKIP_DIRS = {
            ".git",
            "Engine",
            "Saved",
            "Intermediate",
            "Binaries",
            "DerivedDataCache",
        }
    
        # Recursively search for all .uproject files inside the repo
        for root, dirs, files in os.walk(git_root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for file in files:
                if file.endswith(ext):
                    return Path(root) / file

    except Exception as e:
        print(f"Error finding Git root: {e}")
        return

# Get the path of the .uproject file in the repository
script_dir = Path(__file__).parent
uproject_path = os.path.join(script_dir, "My_Project.uproject")

with open(uproject_path, "r", encoding="utf-8") as file:
    project_data = json.load(file)

uproject_engine_version = project_data.get("EngineAssociation", None)
ue_version_path = get_installed_ue_versions().get(uproject_engine_version, "Engine version not found")
ue_editor_path = os.path.join(ue_version_path, "Engine", "Binaries", "Win64", "UnrealEditor.exe")
ue_project_path = find_file_in_repo(".uproject")

# Spawn a Tkinter window to allow the user to choose which version of the file to keep
window = tk.Tk()

def handle_click(option, file_path):
    global window
    global process

    mode = "--" + option
    subprocess.run(["git", "checkout", mode, file_path])
    
    if process:
        process.terminate()
        
    window.destroy()
    return

def custom_button(btn):
    btn.configure(fg="#fff", bg="#373737", border=0)
    btn.pack(side="left", padx=10, expand=True, anchor="center")

def tk_window(file_path):
	global window
	window.title("Unreal Git Diff Tool")
	window.geometry("300x150")
	window.configure(bg="#181818")

	current_btn = tk.Button(window, text="Accept Current (yours)", command=lambda: handle_click("ours", file_path))
	incoming_btn = tk.Button(window, text="Accept Remote (theirs)", command=lambda: handle_click("theirs", file_path))

	custom_button(current_btn)
	custom_button(incoming_btn)

	window.mainloop()

# Launch Unreal Editor in diff mode with the specified files
def launch_unreal_diff():
    global process
    process = subprocess.run([
        ue_editor_path,
        ue_project_path,
        "-diff",
        local,
        remote
    ])
    return

t1 = threading.Thread(target=launch_unreal_diff)

t1.start()
tk_window(merged)
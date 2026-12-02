# git config mergetool.keepBackup false
# git config merge.tool toxdiff
# git config mergetool.toxdiff.cmd 'python "tool/launcher.py" "$LOCAL" "$REMOTE" "$MERGED"'
# git mergetool

import os
import re
import csv
import subprocess
import sys
from pathlib import Path
from typing import Dict

local, remote, merged = (str(Path(p).resolve()) for p in sys.argv[1:4])

git_diff_file_name = "git-diff.toe"
script_dir = Path(__file__).parent
csv_path = script_dir / "files.csv"
toe_path = script_dir / git_diff_file_name

with open(csv_path, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([local])
    writer.writerow([remote])
    writer.writerow([merged])

# Gets a dictionary of the TouchDesigner versions
def query_windows_registry(product: str = "TouchDesigner") -> Dict[str, dict]:
    """Query Windows registry for TouchDesigner or TouchPlayer installations.

    Primary: HKLM\\SOFTWARE\\Derivative\\<product> — version entries matched
    to Path entries by substring.  Fallback for any unmatched versions:
    HKEY_CLASSES_ROOT\\<product>.<version>\\shell\\open\\command which stores
    the executable path directly via file-association registration.
    """
    try:
        import winreg
    except ImportError:
        return {}

    td_dict = {}

    # -- Primary: HKLM path-based lookup --------------------------------
    versions = []
    try:
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            rf"SOFTWARE\Derivative\{product}"
        )

        num_values = winreg.QueryInfoKey(key)[1]

        paths = {}
        for i in range(num_values):
            name, value, vtype = winreg.EnumValue(key, i)
            if name.startswith('Path'):
                paths[name] = value
            elif re.match(r'^\d{4}\.\d+$', name):
                versions.append(name)

        # Match each version to its install path
        for version in versions:
            install_path = None
            for path_name, path_value in paths.items():
                if version in path_value:
                    install_path = path_value
                    break

            if install_path:
                exe_path = os.path.join(install_path, "bin", f"{product}.exe")
                if os.path.exists(exe_path):
                    td_key = f"{product}.{version}"
                    td_dict[td_key] = {
                        'install_path': install_path,
                        'executable': exe_path
                    }

        winreg.CloseKey(key)

    except (WindowsError, FileNotFoundError):
        pass

    # -- Fallback: HKCR file-association lookup for unmatched versions ---
    resolved_versions = {k.split('.', 1)[1] for k in td_dict}
    unmatched = [v for v in versions if v not in resolved_versions]

    if unmatched:
        for version in unmatched:
            hkcr_key_path = rf"{product}.{version}\shell\open\command"
            try:
                command_val = winreg.QueryValue(
                    winreg.HKEY_CLASSES_ROOT, hkcr_key_path
                )
                # Value is typically: "C:\...\TouchDesigner.exe" "%1"
                exe_path = command_val.split('"')[1] if '"' in command_val else None
                if exe_path and os.path.exists(exe_path):
                    td_key = f"{product}.{version}"
                    install_path = os.path.dirname(os.path.dirname(exe_path))
                    td_dict[td_key] = {
                        'install_path': install_path,
                        'executable': exe_path,
                    }
            except OSError:
                pass

    return td_dict

newest_version = max(query_windows_registry().keys())

# Gets the version of TouchDesigner used by the git-diff.toe file
out = subprocess.run([
    os.path.join(query_windows_registry()[newest_version]['install_path'], "bin", "toeexpand.exe"),
    "-b", 
    str(toe_path)
    ], capture_output=True, text=True)

git_diff_version = "TouchDesigner." + out.stdout.split("\n")[1].split(" ")[-1]

# Launches the appropriate version of TouchDesigner with the git-diff.toe file
if git_diff_version in query_windows_registry():
    tdPath = query_windows_registry()[git_diff_version]['executable']
else :
    tdPath = query_windows_registry()[newest_version]['executable']

subprocess.run([
    tdPath,
    str(toe_path)
])
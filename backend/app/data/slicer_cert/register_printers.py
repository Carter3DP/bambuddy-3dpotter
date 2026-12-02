"""Register the Bambuddy printers offered by the certificate setup script."""

import base64
import getpass
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from subprocess import DEVNULL, run

SLICERS = (
    ("BambuStudio", "Bambu Studio", (2, 7, 1), "bambu-studio|BambuStudio|Bambu Studio"),
    ("OrcaSlicer", "OrcaSlicer", (2, 3, 0), "orca-slicer|OrcaSlicer"),
)


def write_config(path, config):
    backup = path.with_name(f"{path.name}.before-bambuddy")
    if not backup.exists():
        shutil.copy2(path, backup)
    # The temporary file contains LAN credentials and starts with mode 0600.
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as output:
        tmp = Path(output.name)
        try:
            json.dump(config, output, ensure_ascii=False, indent=4)
            output.write("\n")
            output.close()
            tmp.replace(path)
        finally:
            if tmp.exists():
                tmp.unlink()


def main(encoded):
    printers = json.loads(base64.b64decode(encoded))
    if not printers:
        return
    # stdin carries this program. Interactive input goes through the terminal.
    with open("/dev/tty", encoding="utf-8") as terminal:
        print("Add the listed Bambuddy virtual printers? [y/N] ", end="", flush=True)
        if terminal.readline().strip().lower() != "y":
            return

    home = Path.home()
    profiles = []
    for folder, label, minimum, process in SLICERS:
        if run(["pgrep", "-ix", process], stdout=DEVNULL, check=False).returncode == 0:
            print(f"Close {label} completely and rerun this script to add printers.")
            continue
        bases = (
            [home / "Library" / "Application Support"]
            if sys.platform == "darwin"
            else [
                Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config"),
                home
                / ".var"
                / "app"
                / ("com.bambulab.BambuStudio" if folder == "BambuStudio" else "io.github.softfever.OrcaSlicer")
                / "config",
            ]
        )
        for base in dict.fromkeys(bases):
            path = base / folder / f"{folder}.conf"
            if not path.is_file() or path.is_symlink():
                continue
            try:
                original = path.read_bytes()
                config = json.loads(original.decode("utf-8-sig"))
                version = re.match(r"^(\d+)\.(\d+)\.(\d+)", config.get("app", {}).get("version", ""))
                if not version or tuple(map(int, version.groups())) < minimum:
                    required = ".".join(map(str, minimum))
                    print(f"Open {label} {required} or newer once, close it, then rerun setup.")
                    continue
                if folder == "OrcaSlicer":
                    config.setdefault("local_machines", {})
                else:
                    config.setdefault("user_access_dev_ip", {})
                config.setdefault("user_access_code", {})
                profiles.append((path, config, folder, original))
            except (ValueError, OSError, AttributeError) as error:
                print(f"Could not read {label} settings: {error}")

    if not profiles:
        print("No compatible slicer settings found. Open the slicer once and close it before rerunning setup.")
        return

    dirty = set()
    sections = ("local_machines", "user_access_dev_ip", "user_access_code", "access_code")
    for printer in printers:
        serial = printer["serial"]
        available = [
            (path, config, folder)
            for path, config, folder, _ in profiles
            if not any(serial in config.get(key, {}) for key in sections)
        ]
        if not available:
            continue
        code = printer.get("access_code")
        if not code:
            # JSON quoting keeps names with control characters readable at the prompt.
            name = json.dumps(printer["name"], ensure_ascii=False)
            code = getpass.getpass(f"Access code for {name} ({printer['ip']}, Enter to skip): ")
        if not code:
            continue
        if len(code) != 8:
            print("Skipped. The access code must be 8 characters.")
            continue
        for path, config, folder in available:
            config["user_access_code"][serial] = code
            if folder == "OrcaSlicer":
                config["local_machines"][serial] = {
                    "dev_name": printer["name"],
                    "dev_ip": printer["ip"],
                    "printer_type": printer["model"],
                }
            else:
                # Bambu Studio 2.7.1's Decode_DevIp accepts dotted IPv4 as-is.
                config["user_access_dev_ip"][serial] = printer["ip"]
            dirty.add(path)

    for path, config, folder, original in profiles:
        if path not in dirty:
            continue
        process = next(process for slicer, _, _, process in SLICERS if slicer == folder)
        if path.read_bytes() != original or run(["pgrep", "-ix", process], stdout=DEVNULL, check=False).returncode == 0:
            print(f"{path.name} is in use or changed during setup. Close the slicer and rerun this script.")
            continue
        write_config(path, config)
        print(f"Added printers to {path.name}.")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except (EOFError, OSError, ValueError, TypeError):
        sys.exit("Could not complete automatic printer setup. Rerun in a terminal with the slicer closed.")

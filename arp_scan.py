import subprocess
from datetime import datetime
import socket
import os

# ======================
# CONFIG
# ======================
log_file = "netwatch_log.txt"

print("🚀 NetWatch Hybrid ARP Pro Started...\n")

# ======================
# DEVICE TYPE DETECTION
# ======================
def get_device_type(mac, name):
    mac = mac.lower()
    name = name.lower()

    if "iphone" in name:
        return "iPhone 📱"
    if "ipad" in name:
        return "iPad 📱"
    if "macbook" in name or "imac" in name or "mac" in name:
        return "Mac 💻"

    if mac.startswith("5c:62:8b"):
        return "Router 📡 (TP-Link)"

    if mac.startswith(("ea:40:ff", "8a:1a:19", "c6:09:07")):
        return "Mobile Device 📱"

    if mac.startswith("01:00:5e"):
        return "Multicast 🌐"

    return "Unknown ❓"

# ======================
# LOG FUNCTION
# ======================
def write_log(text):
    with open(log_file, "a") as f:
        f.write(text + "\n")

# ======================
# FILTER FUNCTION
# ======================
def is_valid(ip, mac):
    mac = mac.lower()

    if "incomplete" in mac:
        return False
    if ip.startswith("169.254"):
        return False
    if ip.startswith("224."):
        return False

    return True

# ======================
# GET ARP TABLE
# ======================
def get_arp_devices():
    result = subprocess.run(["arp", "-a"], capture_output=True, text=True)

    devices = []

    for line in result.stdout.splitlines():
        parts = line.split()

        if len(parts) >= 4:
            ip = parts[1].strip("()")
            mac = parts[3]

            if not is_valid(ip, mac):
                continue

            try:
                name = socket.gethostbyaddr(ip)[0]
            except:
                name = "Unknown"

            device_type = get_device_type(mac, name)

            devices.append((ip, mac, name, device_type))

    return devices

# ======================
# SHOW DASHBOARD
# ======================
def show_devices(devices):
    print("\n📊 Connected Devices:\n")
    print("{:<16} {:<20} {:<25} {:<20}".format("IP", "MAC", "NAME", "TYPE"))
    print("-" * 85)

    for d in devices:
        ip, mac, name, dtype = d
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        line = f"[{now}] DEVICE -> IP: {ip} | MAC: {mac} | NAME: {name} | TYPE: {dtype}"

        print("{:<16} {:<20} {:<25} {:<20}".format(ip, mac, name, dtype))
        write_log(line)

    print("\n📌 Total Devices:", len(devices))

# ======================
# DASHBOARD MENU
# ======================
while True:

    print("\n=============================")
    print("🚀 NetWatch Hybrid Dashboard")
    print("=============================")
    print("1️⃣ Scan Network (ARP)")
    print("2️⃣ Show Logs")
    print("3️⃣ Exit")
    print("=============================")

    choice = input("Choose option: ")

    if choice == "1":
        devices = get_arp_devices()
        show_devices(devices)

    elif choice == "2":
        print("\n📄 Logs:\n")
        if os.path.exists(log_file):
            with open(log_file, "r") as f:
                print(f.read())
        else:
            print("No logs yet ❌")

    elif choice == "3":
        print("👋 Exiting NetWatch...")
        break

    else:
        print("❌ Invalid option")
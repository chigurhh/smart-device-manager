"""
Bright Minds Academy - Smart Device Manager
ACCA5036 Scripting and Programming Concepts

A menu-driven application for registering classroom devices, updating their
connectivity status, listing records and searching by device name. Records
are stored in a JSON file so that they remain available after the program exits.
"""

import json
from pathlib import Path

DATA_FILE = Path("devices.json")
STATUSES = ("online", "offline", "under maintenance")


def load_devices():
    """Load device records from JSON; return an empty list if no file exists."""
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            print("Warning: data file has an unexpected format. Starting empty.")
            return []
        # Basic structural validation prevents malformed records being used.
        valid_devices = []
        for item in data:
            if (isinstance(item, dict)
                    and isinstance(item.get("name"), str)
                    and isinstance(item.get("room"), str)
                    and item.get("status") in STATUSES):
                valid_devices.append(item)
        return valid_devices
    except (json.JSONDecodeError, OSError) as error:
        print(f"Warning: could not read saved data ({error}). Starting empty.")
        return []


def save_devices(devices):
    """Save all device records to the JSON data file."""
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(devices, file, indent=4)
        return True
    except OSError as error:
        print(f"Could not save data: {error}")
        return False


def find_device(devices, name):
    """Return the matching device dictionary, or None if it is not found."""
    target = name.strip().casefold()
    for device in devices:
        if device["name"].casefold() == target:
            return device
    return None


def add_device(devices):
    """Collect, validate and add a new device."""
    name = input("Device name: ").strip()
    room = input("Room: ").strip()

    if not name or not room:
        print("Both device name and room are required.")
        return

    if find_device(devices, name) is not None:
        print("A device with that name already exists.")
        return

    devices.append({"name": name, "room": room, "status": "offline"})
    if save_devices(devices):
        print(f"{name} added in {room}; initial status: offline.")


def update_status(devices):
    """Update the status of an existing device after validating the new value."""
    name = input("Device to update: ").strip()
    device = find_device(devices, name)

    if device is None:
        print("Device not found.")
        return

    print("Available statuses:", ", ".join(STATUSES))
    new_status = input("New status: ").strip().casefold()

    if new_status not in STATUSES:
        print("Invalid status. No changes were made.")
        return

    device["status"] = new_status
    if save_devices(devices):
        print(f"{device['name']} is now {new_status}.")


def list_devices(devices):
    """Display all devices in a readable tabular format."""
    if not devices:
        print("No devices are registered.")
        return

    print(f"\n{'DEVICE NAME':<25} {'ROOM':<18} STATUS")
    print("-" * 62)
    for device in devices:
        print(f"{device['name']:<25} {device['room']:<18} {device['status']}")
    print()


def search_device(devices):
    """Find one device by name and display its details."""
    name = input("Search device name: ").strip()
    device = find_device(devices, name)

    if device is None:
        print("Device not found.")
        return

    print(f"Name:   {device['name']}")
    print(f"Room:   {device['room']}")
    print(f"Status: {device['status']}")


def main():
    """Run the menu until the user selects Exit."""
    devices = load_devices()

    while True:
        print("\nBRIGHT MINDS ACADEMY - DEVICE MANAGER")
        print("1 - Add device")
        print("2 - Update device status")
        print("3 - List all devices")
        print("4 - Search for a device")
        print("5 - Exit")

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            add_device(devices)
        elif choice == "2":
            update_status(devices)
        elif choice == "3":
            list_devices(devices)
        elif choice == "4":
            search_device(devices)
        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Invalid menu option. Enter a number from 1 to 5.")


if __name__ == "__main__":
    main()

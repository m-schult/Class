#!/usr/bin/env python3
"""
Script to generate a weekly time allocation profile for each person in the
`People` directory based on the guidelines defined in
`Time-for-Tasks Guidelines for the MassHealth PCA Program.txt`.

The format of the output file `results.txt` is:

    <file name>
    service_1: min-max minutes
    service_2: min-max minutes
    ...
    Total minutes: min-max

All profiles are written to the same directory as this script.
"""

import os
import re

GUIDELINES_FILE = "Time-for-Tasks Guidelines for the MassHealth PCA Program.txt"
PEOPLE_DIR = "People"
OUTPUT_FILE = "results.txt"
IGNORE_FILES = {"Sample_Results.txt"}

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def parse_guidelines(path: str) -> dict:
    """Parse the guidelines file.

    Each line in the guidelines file should be of the form:

    Service Name: min - max minutes

    The function returns a dictionary mapping the service name (lowercase,
    stripped) to a tuple of (min_minutes, max_minutes).
    """
    guidelines = {}
    pattern = re.compile(r"^(.+?):\s*(\d+)\s*-\s*(\d+).*$")
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = pattern.match(line)
            if m:
                service = m.group(1).strip().lower()
                min_m = int(m.group(2))
                max_m = int(m.group(3))
                guidelines[service] = (min_m, max_m)
    return guidelines


def read_person_file(path: str) -> list:
    """Return a list of services requested in a person's file.

    The file may contain one service name per line, blank lines are ignored.
    Service names are matched case‑insensitively against the guidelines.
    """
    services = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            svc = line.strip().lower()
            if svc:
                services.append(svc)
    return services


def generate_profile(file_name: str, services: list, guidelines: dict) -> str:
    """Return the profile string for a single person.

    Parameters
    ----------
    file_name: name of the person file
    services: list of service names read from the file
    guidelines: dict mapping service canonical name to (min, max)
    """
    lines = [file_name]
    total_min = 0
    total_max = 0

    for svc in services:
        key = svc.lower()
        if key in guidelines:
            min_m, max_m = guidelines[key]
        else:
            # If a service isn't in the guidelines treat it as 0 minutes
            min_m, max_m = 0, 0
        total_min += min_m
        total_max += max_m
        # Preserve original case from the file for nicer output
        lines.append(f"{svc}: {min_m}-{max_m} minutes")

    lines.append(f"Total minutes: {total_min}-{total_max}")
    return "\n".join(lines)


def main():
    # Resolve absolute paths relative to this script
    base_dir = os.path.abspath(os.path.dirname(__file__))
    guidelines_path = os.path.join(base_dir, GUIDELINES_FILE)
    people_dir = os.path.join(base_dir, PEOPLE_DIR)
    output_path = os.path.join(base_dir, OUTPUT_FILE)

    # Validate presence of required files/directories
    if not os.path.isfile(guidelines_path):
        raise FileNotFoundError(f"Guidelines file '{guidelines_path}' not found.")
    if not os.path.isdir(people_dir):
        raise NotADirectoryError(f"People directory '{people_dir}' not found.")

    guidelines = parse_guidelines(guidelines_path)

    profiles = []
    for entry in sorted(os.listdir(people_dir)):
        if entry in IGNORE_FILES:
            continue
        if not entry.lower().endswith(".txt"):
            continue
        file_path = os.path.join(people_dir, entry)
        services = read_person_file(file_path)
        profile = generate_profile(entry, services, guidelines)
        profiles.append(profile)

    # Write the results file
    with open(output_path, "w", encoding="utf-8") as out_f:
        out_f.write("\n\n".join(profiles))
        out_f.write("\n")  # Ensure final newline
    print(f"Profiles written to {output_path}")


if __name__ == "__main__":
    main()

# Voting System 1.0

## Overview

This repository contains a prototype voting system built in Python. It includes both a command-line interface and several graphical user interface (GUI) versions that simulate voter verification, national and regional voting, and admin result viewing.

The project uses SQLite to store voters, candidate vote tallies, and voting status. It is designed as a demo/prototype and includes sample voter accounts for testing.

## Contents

- `System.py` - CLI-based voting application with biometric scan simulation, voter verification, national and regional voting, and admin results display.
- `Voting_gui.py` - Main GUI version with a South African-themed election interface, biometric scan simulation, regional voting based on voter region, and admin results.
- `voting_gui2.py` - Early GUI prototype with a simplified voting flow and test voter IDs.
- `voting_gui3.py` - Alternative GUI variation with similar functionality and customizable appearance.
- `voting_gui4.py` - Another GUI prototype that records national votes to parties and includes secret admin access.
- `voting_system.db` - SQLite database used by the GUI applications.
- `voting.db` - SQLite database used by one GUI prototype.

## Features

- Voter verification using ID input and simulated biometric scan.
- National and regional election voting.
- Sample voter data preloaded for testing.
- Admin access for viewing results (default password: `admin123`).
- GUI implementations use `customtkinter` and `tkinter`.

## Requirements

- Python 3.8+ (recommended)
- `tkinter` (usually included with Python)
- `customtkinter`

### Install dependencies

```bash
pip install customtkinter
```

## Running the Project

### Command-line version

```bash
python System.py
```

### GUI version

The most complete GUI version appears to be `Voting_gui.py`.

```bash
python Voting_gui.py
```

### Other GUI prototypes

- `python voting_gui2.py`
- `python voting_gui3.py`
- `python voting_gui4.py`

## Test Data

Sample IDs and voters are seeded into the database for testing. Common sample IDs include:

- `ID123`
- `ID456`
- `ID789`
- `ID999`
- `1234567890987`

## Admin Access

- Admin login is available in the CLI and GUI versions.
- Default password used in the project is `admin123`.

> Note: This project is a simulation/prototype and is not production-ready. It includes hardcoded security values and simplified vote handling.

## Notes

- `Voting_gui.py` uses `voting_system.db` and provides the most polished UI experience.
- `voting_gui2.py` uses `voting.db` and is a basic demo of the GUI workflow.
- The database files are created automatically if they do not exist.

## Recommended Start

For a full interactive UI experience, run:

```bash
python Voting_gui.py
```

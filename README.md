# PetCare Clinic Management System

A command-line Python program for managing a small veterinary clinic. It lets staff register pets, schedule appointments, record treatments and bills, track vaccinations, view medical history, see clinic analytics, and generate a text report.

## Features

- **Pet registration:** add, search, display, update, and delete pets (deleting only marks a pet inactive, so its history is kept).
- **Owner view:** list pets grouped by owner.
- **Appointments:** schedule visits with a doctor, prevent double-booking the same doctor at the same time, and update status (Scheduled, Completed, Cancelled).
- **Treatment records:** store diagnosis, treatment, category, and medicine and treatment charges. The total bill is calculated automatically.
- **Vaccinations:** record vaccines with the date given and the next due date.
- **Medical history:** view every appointment, treatment, and vaccine for one pet.
- **Analytics:** top treated animal types, total revenue, common treatment categories, average cost, vaccines due within 7 days, and appointment counts per doctor.
- **Report:** save a summary to `report.txt`.

## Requirements

- Python 3.8 or newer
- No external libraries. The program uses only the standard library (`csv`, `json`, `datetime`, `collections`).

## How to Run

```bash
python petcare.py
```

A numbered menu appears. Enter a number to choose an action, or `0` to save and exit.

## Data Files

The program creates and updates these files in the same folder:

| File | Contents |
|------|----------|
| `pets.csv` | Pet details (ID, name, type, breed, age, owner, active status) |
| `appointments.json` | Scheduled, completed, and cancelled appointments |
| `treatments.json` | Diagnosis, treatment, and charges for completed appointments |
| `vaccinations.json` | Vaccination records and due dates |
| `report.txt` | Generated report (created when you choose "Generate report") |

If `pets.csv` is missing, the program starts with an empty clinic.

## How the Code Is Organized

- **Files:** loading and saving the CSV and JSON data.
- **Input checks:** functions that keep asking until the input is valid (non-blank text, whole numbers, dates in `YYYY-MM-DD` format, times in `HH:MM` format).
- **Pet functions:** registration, search, update, and deletion.
- **Appointment and treatment functions:** scheduling, billing, status changes, and history.
- **Analytics and report:** calculations and the report file.
- **Menu:** maps each menu number to a function and runs the main loop.

## Notes

- Pet IDs, appointment IDs, and vaccination IDs are entered by the user and must be unique.
- Records are stored as plain text files, so this program suits a small clinic or a learning project. It is not designed for many users editing at the same time.

## Author

- Deeksha K A
- C Sahithi Siri
- Chaitra
- Himasri

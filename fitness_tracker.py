import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime, timedelta


# ============================================================
# FITNESS TRACKER
# CodeAlpha Internship - Task 3
# ============================================================

DATA_FILE = "fitness_data.json"

activities = []


# ============================================================
# DATA STORAGE
# ============================================================

def load_data():
    """Load saved fitness records from JSON file."""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_data():
    """Save fitness records to JSON file."""
    try:
        with open(DATA_FILE, "w") as file:
            json.dump(activities, file, indent=4)
    except OSError as error:
        messagebox.showerror(
            "Storage Error",
            f"Could not save data:\n{error}"
        )


# ============================================================
# DASHBOARD
# ============================================================

def calculate_summary():
    """Calculate today's and last 7 days' fitness statistics."""

    today = datetime.now().date()
    week_start = today - timedelta(days=6)

    today_minutes = 0
    today_calories = 0
    week_minutes = 0
    week_calories = 0

    for record in activities:
        try:
            record_date = datetime.strptime(
                record["date"],
                "%Y-%m-%d"
            ).date()
        except (KeyError, ValueError):
            continue

        duration = float(record.get("duration", 0))
        calories = float(record.get("calories", 0))

        if record_date == today:
            today_minutes += duration
            today_calories += calories

        if week_start <= record_date <= today:
            week_minutes += duration
            week_calories += calories

    return (
        today_minutes,
        today_calories,
        week_minutes,
        week_calories
    )


def update_dashboard():
    """Update dashboard statistics."""

    today_minutes, today_calories, week_minutes, week_calories = (
        calculate_summary()
    )

    today_minutes_label.config(
        text=f"{today_minutes:.0f} min"
    )

    today_calories_label.config(
        text=f"{today_calories:.0f} kcal"
    )

    week_minutes_label.config(
        text=f"{week_minutes:.0f} min"
    )

    week_calories_label.config(
        text=f"{week_calories:.0f} kcal"
    )


# ============================================================
# ACTIVITY FUNCTIONS
# ============================================================

def add_activity():
    """Add a new fitness activity."""

    activity = activity_var.get().strip()
    duration = duration_entry.get().strip()
    calories = calories_entry.get().strip()

    if not activity or not duration or not calories:
        messagebox.showwarning(
            "Missing Information",
            "Please fill in all fields."
        )
        return

    try:
        duration = float(duration)
        calories = float(calories)

        if duration <= 0:
            raise ValueError

        if calories < 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Enter a valid duration and calorie value."
        )
        return

    record = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "activity": activity,
        "duration": duration,
        "calories": calories
    }

    activities.append(record)
    save_data()

    clear_inputs()
    update_records()
    update_dashboard()

    messagebox.showinfo(
        "Success",
        "Activity added successfully!"
    )


def delete_activity():
    """Delete the selected activity."""

    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "Select Activity",
            "Please select an activity to delete."
        )
        return

    item = selected[0]
    index = tree.index(item)

    if index >= len(activities):
        return

    confirm = messagebox.askyesno(
        "Delete Activity",
        "Are you sure you want to delete this activity?"
    )

    if confirm:
        activities.pop(index)
        save_data()
        update_records()
        update_dashboard()


def clear_all_records():
    """Delete all saved fitness records."""

    if not activities:
        messagebox.showinfo(
            "No Records",
            "There are no records to delete."
        )
        return

    confirm = messagebox.askyesno(
        "Clear All Records",
        "Are you sure you want to delete ALL fitness records?"
    )

    if confirm:
        activities.clear()
        save_data()
        update_records()
        update_dashboard()

        messagebox.showinfo(
            "Success",
            "All fitness records have been deleted."
        )


def clear_inputs():
    """Clear activity input fields."""

    activity_var.set("")
    duration_entry.delete(0, tk.END)
    calories_entry.delete(0, tk.END)


# ============================================================
# RECORD TABLE
# ============================================================

def update_records():
    """Refresh the activity table."""

    for item in tree.get_children():
        tree.delete(item)

    for record in activities:
        tree.insert(
            "",
            tk.END,
            values=(
                record.get("date", ""),
                record.get("activity", ""),
                f"{float(record.get('duration', 0)):.0f}",
                f"{float(record.get('calories', 0)):.0f}"
            )
        )


# ============================================================
# PROGRESS GRAPH
# ============================================================

def show_progress():
    """Display a 7-day activity progress graph."""

    if not activities:
        messagebox.showinfo(
            "No Data",
            "Add at least one fitness activity first."
        )
        return

    progress_window = tk.Toplevel(root)
    progress_window.title("Weekly Fitness Progress")
    progress_window.geometry("800x550")
    progress_window.resizable(False, False)

    title = tk.Label(
        progress_window,
        text="📈 Last 7 Days - Activity Progress",
        font=("Arial", 20, "bold")
    )
    title.pack(pady=15)

    canvas = tk.Canvas(
        progress_window,
        width=750,
        height=400,
        bg="white",
        highlightthickness=1
    )
    canvas.pack(pady=10)

    today = datetime.now().date()

    dates = [
        today - timedelta(days=i)
        for i in range(6, -1, -1)
    ]

    daily_minutes = []

    for date in dates:
        total = 0

        for record in activities:
            try:
                record_date = datetime.strptime(
                    record["date"],
                    "%Y-%m-%d"
                ).date()

                if record_date == date:
                    total += float(record.get("duration", 0))

            except (KeyError, ValueError):
                continue

        daily_minutes.append(total)

    max_value = max(daily_minutes)

    if max_value == 0:
        max_value = 1

    # Chart dimensions
    left = 70
    top = 40
    bottom = 340
    chart_height = bottom - top

    bar_width = 55
    gap = 35

    # Axes
    canvas.create_line(
        left,
        top,
        left,
        bottom,
        width=2
    )

    canvas.create_line(
        left,
        bottom,
        720,
        bottom,
        width=2
    )

    # Y-axis label
    canvas.create_text(
        25,
        190,
        text="Minutes",
        angle=90,
        font=("Arial", 10, "bold")
    )

    # Bars
    for i, value in enumerate(daily_minutes):

        x1 = left + 20 + i * (bar_width + gap)
        x2 = x1 + bar_width

        bar_height = (
            value / max_value
        ) * chart_height

        y1 = bottom - bar_height

        canvas.create_rectangle(
            x1,
            y1,
            x2,
            bottom
        )

        # Value above bar
        canvas.create_text(
            (x1 + x2) / 2,
            y1 - 12,
            text=f"{value:.0f}",
            font=("Arial", 9, "bold")
        )

        # Date below bar
        canvas.create_text(
            (x1 + x2) / 2,
            bottom + 20,
            text=dates[i].strftime("%d/%m"),
            font=("Arial", 9)
        )

    legend = tk.Label(
        progress_window,
        text="Daily exercise duration in minutes",
        font=("Arial", 11)
    )
    legend.pack(pady=5)


# ============================================================
# MAIN WINDOW
# ============================================================

root = tk.Tk()

root.title("Fitness Tracker - CodeAlpha Task 3")
root.geometry("950x720")
root.resizable(False, False)


# ============================================================
# TITLE
# ============================================================

title_label = tk.Label(
    root,
    text="🏃 FITNESS TRACKER",
    font=("Arial", 27, "bold")
)

title_label.pack(pady=(20, 5))


subtitle_label = tk.Label(
    root,
    text="Track your daily fitness activities and progress",
    font=("Arial", 11)
)

subtitle_label.pack(pady=(0, 15))


# ============================================================
# INPUT SECTION
# ============================================================

input_frame = tk.LabelFrame(
    root,
    text="  📝 Log Activity  ",
    font=("Arial", 13, "bold"),
    padx=15,
    pady=12
)

input_frame.pack(
    padx=30,
    pady=5,
    fill="x"
)


# Activity

tk.Label(
    input_frame,
    text="Activity:",
    font=("Arial", 11, "bold")
).grid(
    row=0,
    column=0,
    padx=10,
    pady=10
)

activity_var = tk.StringVar()

activity_box = ttk.Combobox(
    input_frame,
    textvariable=activity_var,
    values=[
        "Walking",
        "Running",
        "Cycling",
        "Swimming",
        "Yoga",
        "Gym",
        "Dancing",
        "Other"
    ],
    state="readonly",
    width=18
)

activity_box.grid(
    row=0,
    column=1,
    padx=10
)


# Duration

tk.Label(
    input_frame,
    text="Duration (min):",
    font=("Arial", 11, "bold")
).grid(
    row=0,
    column=2,
    padx=10
)

duration_entry = tk.Entry(
    input_frame,
    width=20
)

duration_entry.grid(
    row=0,
    column=3,
    padx=10
)


# Calories

tk.Label(
    input_frame,
    text="Calories (kcal):",
    font=("Arial", 11, "bold")
).grid(
    row=1,
    column=0,
    padx=10,
    pady=10
)

calories_entry = tk.Entry(
    input_frame,
    width=20
)

calories_entry.grid(
    row=1,
    column=1,
    padx=10
)


# Add button

add_button = tk.Button(
    input_frame,
    text="➕ Add Activity",
    font=("Arial", 11, "bold"),
    width=18,
    command=add_activity
)

add_button.grid(
    row=1,
    column=3,
    padx=10,
    pady=10
)


# ============================================================
# DASHBOARD
# ============================================================

dashboard_frame = tk.LabelFrame(
    root,
    text="  📊 Fitness Dashboard  ",
    font=("Arial", 13, "bold"),
    padx=10,
    pady=10
)

dashboard_frame.pack(
    padx=30,
    pady=10,
    fill="x"
)


# Today's minutes

today_frame = tk.Frame(dashboard_frame)
today_frame.grid(row=0, column=0, padx=40)


tk.Label(
    today_frame,
    text="TODAY",
    font=("Arial", 11, "bold")
).pack()

today_minutes_label = tk.Label(
    today_frame,
    text="0 min",
    font=("Arial", 18, "bold")
)

today_minutes_label.pack()


# Today's calories

today_calorie_frame = tk.Frame(dashboard_frame)
today_calorie_frame.grid(row=0, column=1, padx=40)


tk.Label(
    today_calorie_frame,
    text="TODAY CALORIES",
    font=("Arial", 11, "bold")
).pack()

today_calories_label = tk.Label(
    today_calorie_frame,
    text="0 kcal",
    font=("Arial", 18, "bold")
)

today_calories_label.pack()


# Weekly minutes

week_frame = tk.Frame(dashboard_frame)
week_frame.grid(row=0, column=2, padx=40)


tk.Label(
    week_frame,
    text="LAST 7 DAYS",
    font=("Arial", 11, "bold")
).pack()

week_minutes_label = tk.Label(
    week_frame,
    text="0 min",
    font=("Arial", 18, "bold")
)

week_minutes_label.pack()


# Weekly calories

week_calorie_frame = tk.Frame(dashboard_frame)
week_calorie_frame.grid(row=0, column=3, padx=40)


tk.Label(
    week_calorie_frame,
    text="WEEK CALORIES",
    font=("Arial", 11, "bold")
).pack()

week_calories_label = tk.Label(
    week_calorie_frame,
    text="0 kcal",
    font=("Arial", 18, "bold")
)

week_calories_label.pack()


# ============================================================
# RECORDS TABLE
# ============================================================

records_frame = tk.LabelFrame(
    root,
    text="  📋 Activity Records  ",
    font=("Arial", 13, "bold"),
    padx=10,
    pady=10
)

records_frame.pack(
    padx=30,
    pady=5,
    fill="both"
)


columns = (
    "Date",
    "Activity",
    "Duration (min)",
    "Calories (kcal)"
)

tree = ttk.Treeview(
    records_frame,
    columns=columns,
    show="headings",
    height=8
)

for column in columns:
    tree.heading(
        column,
        text=column
    )

    tree.column(
        column,
        width=200,
        anchor="center"
    )

tree.pack(
    side="left",
    fill="both",
    expand=True
)


# Scrollbar

scrollbar = ttk.Scrollbar(
    records_frame,
    orient="vertical",
    command=tree.yview
)

scrollbar.pack(
    side="right",
    fill="y"
)

tree.configure(
    yscrollcommand=scrollbar.set
)


# ============================================================
# BUTTONS
# ============================================================

button_frame = tk.Frame(root)

button_frame.pack(pady=15)


progress_button = tk.Button(
    button_frame,
    text="📈 View Progress",
    font=("Arial", 11, "bold"),
    width=18,
    command=show_progress
)

progress_button.grid(
    row=0,
    column=0,
    padx=5
)


delete_button = tk.Button(
    button_frame,
    text="🗑️ Delete Selected",
    font=("Arial", 11, "bold"),
    width=18,
    command=delete_activity
)

delete_button.grid(
    row=0,
    column=1,
    padx=5
)


clear_button = tk.Button(
    button_frame,
    text="🧹 Clear All",
    font=("Arial", 11, "bold"),
    width=18,
    command=clear_all_records
)

clear_button.grid(
    row=0,
    column=2,
    padx=5
)


exit_button = tk.Button(
    button_frame,
    text="❌ Exit",
    font=("Arial", 11, "bold"),
    width=15,
    command=root.destroy
)

exit_button.grid(
    row=0,
    column=3,
    padx=5
)


# ============================================================
# START APPLICATION
# ============================================================

activities = load_data()

update_records()
update_dashboard()

root.mainloop()
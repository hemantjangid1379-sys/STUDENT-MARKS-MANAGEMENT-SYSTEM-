import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import matplotlib.pyplot as plt
from PIL import Image, ImageTk
import os

# ---------------------- DATABASE ---------------------- #
def init_db():
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id TEXT PRIMARY KEY,
            name TEXT,
            math INTEGER,
            science INTEGER,
            english INTEGER,
            computer INTEGER,
            history INTEGER,
            average REAL,
            photo TEXT
        )
    """)
    conn.commit()
    conn.close()


def insert_student(student):
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO students (id, name, math, science, english, computer, history, average, photo)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (student["ID"], student["Name"], student["Math"], student["Science"], student["English"],
          student["Computer"], student["History"], student["Average"], student["Photo"]))
    conn.commit()
    conn.close()


def fetch_all_students():
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    c.execute("SELECT * FROM students")
    rows = c.fetchall()
    conn.close()
    return [
        {"ID": r[0], "Name": r[1], "Math": r[2], "Science": r[3],
         "English": r[4], "Computer": r[5], "History": r[6],
         "Average": r[7], "Photo": r[8]}
        for r in rows
    ]


def delete_student(student_id):
    conn = sqlite3.connect("students.db")
    c = conn.cursor()
    c.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()


# ---------------------- SORTING & SEARCHING ---------------------- #
def merge_sort(data, key, ascending=True):
    if len(data) <= 1:
        return data
    mid = len(data)//2
    left = merge_sort(data[:mid], key, ascending)
    right = merge_sort(data[mid:], key, ascending)
    return merge(left, right, key, ascending)


def merge(left, right, key, ascending):
    result = []
    while left and right:
        if (left[0][key] <= right[0][key]) == ascending:
            result.append(left.pop(0))
        else:
            result.append(right.pop(0))
    result.extend(left or right)
    return result


def linear_search(data, query):
    query = str(query).lower()
    return [s for s in data if query in s["Name"].lower() or query == str(s["ID"]).lower()]


# ---------------------- GUI ---------------------- #
class StudentManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("🎓 Student Management System (DAA Project)")
        self.root.geometry("1100x650")
        self.root.config(bg="#eaf2f8")

        init_db()
        self.photo_path = None

        # Title
        title = tk.Label(root, text="🎓 Student Marks Management System",
                         font=("Helvetica", 20, "bold"), bg="#1a5276", fg="white", pady=10)
        title.pack(fill=tk.X)

        # Frame for entries
        frame = tk.LabelFrame(root, text="Enter Student Details", bg="#d6eaf8",
                              font=("Helvetica", 13, "bold"), padx=10, pady=10)
        frame.place(x=20, y=70, width=960, height=300)

        # Name and ID
        tk.Label(frame, text="Student Name:", bg="#d6eaf8", font=("Helvetica", 12)).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.name_entry = tk.Entry(frame, width=25)
        self.name_entry.grid(row=0, column=1, padx=10)

        tk.Label(frame, text="Student ID:", bg="#d6eaf8", font=("Helvetica", 12)).grid(row=0, column=2, padx=10, pady=10, sticky="w")
        self.id_entry = tk.Entry(frame, width=20)
        self.id_entry.grid(row=0, column=3, padx=10)

        subjects = ["Math", "Science", "English", "Computer", "History"]
        self.marks_entries = {}
        for i, subject in enumerate(subjects):
            tk.Label(frame, text=f"{subject}:", bg="#d6eaf8", font=("Helvetica", 12)).grid(row=(i//2)+1, column=(i%2)*2, padx=10, pady=10, sticky="w")
            entry = tk.Entry(frame, width=10)
            entry.grid(row=(i//2)+1, column=(i%2)*2+1, padx=10)
            self.marks_entries[subject] = entry

        tk.Button(frame, text="Upload Photo", command=self.upload_photo,
                  bg="#2874a6", fg="white", font=("Helvetica", 10, "bold")).grid(row=3, column=3, padx=10, pady=10)

        # Buttons Frame
        button_frame = tk.Frame(root, bg="#eaf2f8")
        button_frame.place(x=20, y=380, width=960, height=60)

        buttons = [
            ("Add Student", self.add_student, "#117a65"),
            ("View All", self.update_table, "#1f618d"),
            ("Search Student", self.search_student, "#9a7d0a"),
            ("Sort Records", self.sort_records, "#af601a"),
            ("Progress Chart", self.show_chart, "#884ea0"),
            ("Delete Record", self.delete_selected_student, "#cb4335"),
            ("Query Tools", self.open_query_window, "#76448a")
        ]

        for i, (text, cmd, color) in enumerate(buttons):
            tk.Button(button_frame, text=text, command=cmd, bg=color, fg="white",
                      width=15, font=("Helvetica", 10, "bold")).grid(row=0, column=i, padx=10, pady=10)

        # Table
        self.tree = ttk.Treeview(root, columns=("Name", "ID", "Math", "Science",
                                                "English", "Computer", "History", "Average"), show="headings")
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.place(x=20, y=460, width=960, height=230)

        self.update_table()

    # ---------------------- FUNCTIONS ---------------------- #
    def upload_photo(self):
        path = filedialog.askopenfilename(title="Select Student Photo",
                                          filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if path:
            self.photo_path = path
            messagebox.showinfo("Success", "Photo uploaded successfully!")

    def add_student(self):
        name = self.name_entry.get().strip()
        sid = self.id_entry.get().strip()

        if not sid or not name:
            messagebox.showerror("Error", "Student Name and ID are required!")
            return

        try:
            marks = {}
            for subject, entry in self.marks_entries.items():
                val = float(entry.get())
                if val < 0 or val > 100:
                    raise ValueError
                marks[subject] = val
        except ValueError:
            messagebox.showerror("Error", "Please enter valid marks (0-100).")
            return

        avg = sum(marks.values()) / len(marks)
        student = {"ID": sid, "Name": name, **marks, "Average": avg, "Photo": self.photo_path}

        try:
            insert_student(student)
            messagebox.showinfo("Success", "Student record added successfully!")
            self.update_table()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists!")

    def update_table(self, data=None):
        for i in self.tree.get_children():
            self.tree.delete(i)
        data = data if data else fetch_all_students()
        for s in data:
            self.tree.insert("", tk.END, values=(s["Name"], s["ID"], s["Math"], s["Science"],
                                                 s["English"], s["Computer"], s["History"], round(s["Average"], 2)))

    def delete_selected_student(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Select Record", "Please select a student record to delete.")
            return
        values = self.tree.item(selected_item, "values")
        student_id = values[1]
        confirm = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to delete record for ID: {student_id}?")
        if confirm:
            delete_student(student_id)
            messagebox.showinfo("Deleted", f"Student record (ID: {student_id}) deleted successfully.")
            self.update_table()

    def search_student(self):
        popup = tk.Toplevel(self.root)
        popup.title("Search Student")
        popup.geometry("300x150")
        tk.Label(popup, text="Enter Student Name or ID:").pack(pady=10)
        entry = ttk.Entry(popup)
        entry.pack(pady=5)

        def perform_search():
            query = entry.get().strip()
            if not query:
                messagebox.showwarning("Input Required", "Please enter a Name or ID.")
                return
            data = fetch_all_students()
            result = linear_search(data, query)
            if result:
                self.update_table(result)
            else:
                messagebox.showinfo("Not Found", "No record found.")
            popup.destroy()

        ttk.Button(popup, text="Search", command=perform_search).pack(pady=10)

    def sort_records(self):
        popup = tk.Toplevel(self.root)
        popup.title("Sort Records")
        popup.geometry("300x200")

        sort_order = tk.StringVar(value="Ascending")
        tk.Label(popup, text="Select Sort Order:", font=("Helvetica", 12, "bold")).pack(pady=10)
        tk.Radiobutton(popup, text="Ascending", variable=sort_order, value="Ascending").pack()
        tk.Radiobutton(popup, text="Descending", variable=sort_order, value="Descending").pack()

        def perform_sort():
            data = fetch_all_students()
            sorted_data = merge_sort(data, "Average", ascending=(sort_order.get() == "Ascending"))
            self.update_table(sorted_data)
            popup.destroy()

        ttk.Button(popup, text="Sort", command=perform_sort).pack(pady=10)

    def show_chart(self):
        chart_popup = tk.Toplevel(self.root)
        chart_popup.title("Generate Progress Chart")
        chart_popup.geometry("400x250")
        chart_popup.configure(bg="#f5f5f5")

        tk.Label(chart_popup, text="Enter Student Name or ID:",
                 font=("Helvetica", 12, "bold"), bg="#f5f5f5").pack(pady=10)
        entry = ttk.Entry(chart_popup, width=30)
        entry.pack(pady=5)

        tk.Label(chart_popup, text="Select Chart Type:",
                 font=("Helvetica", 12, "bold"), bg="#f5f5f5").pack(pady=10)
        chart_type = tk.StringVar(value="Bar Chart")
        chart_menu = ttk.Combobox(chart_popup, textvariable=chart_type,
                                  values=["Bar Chart", "Line Chart", "Pie Chart"], state="readonly", width=20)
        chart_menu.pack(pady=5)

        def generate_chart():
            query = entry.get().strip()
            if not query:
                messagebox.showwarning("Input Required", "Please enter a Name or ID.")
                return
            students = fetch_all_students()
            result = linear_search(students, query)
            if not result:
                messagebox.showinfo("Not Found", f"No student found for {query}")
                return
            student = result[0]
            subjects = ["Math", "Science", "English", "Computer", "History"]
            marks = [student[s] for s in subjects]
            fig, ax = plt.subplots(figsize=(5, 4))
            if chart_type.get() == "Bar Chart":
                ax.bar(subjects, marks, color="#007acc")
            elif chart_type.get() == "Line Chart":
                ax.plot(subjects, marks, marker="o", color="#007acc")
            else:
                ax.pie(marks, labels=subjects, autopct="%1.1f%%")
            if chart_type.get() != "Pie Chart":
                ax.set_ylim(0, 100)
                ax.set_ylabel("Marks")
                ax.set_title(f"{student['Name']} (ID: {student['ID']})")
            plt.tight_layout()
            plt.show()
            chart_popup.destroy()

        ttk.Button(chart_popup, text="Generate Chart", command=generate_chart).pack(pady=15)

    # ---------------------- QUERY FUNCTIONS ---------------------- #
    def open_query_window(self):
        popup = tk.Toplevel(self.root)
        popup.title("SQL Query Tools")
        popup.geometry("400x600")
        popup.config(bg="#f8f9f9")

        queries = [
            ("Count Students", self.count_students),
            ("Average Marks", self.show_avg_marks),
            ("Top Student", self.show_top_student),
            ("Lowest Student", self.show_lowest_student),
            ("Add Grade Column", self.add_grade_column),
            ("Assign Grades", self.assign_grades),
            ("Grade Summary", self.show_grade_summary),
            ("Filter 60–80 Avg", self.filter_range),
            ("Distinct Names", self.show_unique_names)
        ]

        for (text, cmd) in queries:
            tk.Button(popup, text=text, command=cmd,
                      bg="#2e86c1", fg="white", width=25, font=("Helvetica", 10, "bold")).pack(pady=8)

    def count_students(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM students")
        count = c.fetchone()[0]
        conn.close()
        messagebox.showinfo("Total Students", f"Total Students: {count}")

    def show_avg_marks(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT AVG(math), AVG(science), AVG(english), AVG(computer), AVG(history) FROM students")
        result = c.fetchone()
        conn.close()
        subjects = ["Math", "Science", "English", "Computer", "History"]
        plt.bar(subjects, result)
        plt.title("Average Marks per Subject")
        plt.ylabel("Average Marks")
        plt.show()

    def show_top_student(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT name, MAX(average) FROM students")
        name, avg = c.fetchone()
        conn.close()
        messagebox.showinfo("Top Student", f"🏆 {name}\nAverage: {avg:.2f}")

    def show_lowest_student(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT name, MIN(average) FROM students")
        name, avg = c.fetchone()
        conn.close()
        messagebox.showinfo("Lowest Student", f"😔 {name}\nAverage: {avg:.2f}")

    def add_grade_column(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        try:
            c.execute("ALTER TABLE students ADD COLUMN grade TEXT")
            conn.commit()
            messagebox.showinfo("Success", "Grade column added.")
        except:
            messagebox.showwarning("Notice", "Grade column already exists.")
        conn.close()

    def assign_grades(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("""
            UPDATE students
            SET grade = CASE
                WHEN average >= 85 THEN 'A'
                WHEN average >= 70 THEN 'B'
                WHEN average >= 50 THEN 'C'
                ELSE 'D'
            END
        """)
        conn.commit()
        conn.close()
        messagebox.showinfo("Grades Assigned", "Grades updated successfully.")

    def show_grade_summary(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT grade, COUNT(*) FROM students GROUP BY grade")
        data = c.fetchall()
        conn.close()
        grades = [row[0] for row in data]
        counts = [row[1] for row in data]
        plt.bar(grades, counts)
        plt.title("Number of Students per Grade")
        plt.ylabel("Count")
        plt.show()

    def filter_range(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT * FROM students WHERE average BETWEEN 60 AND 80")
        data = c.fetchall()
        conn.close()
        message = "\n".join([f"{row[1]} - {row[7]:.2f}" for row in data])
        messagebox.showinfo("Students (60–80 Avg)", message or "No records found.")

    def show_unique_names(self):
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT DISTINCT name FROM students")
        data = c.fetchall()
        conn.close()
        names = "\n".join([row[0] for row in data])
        messagebox.showinfo("Unique Names", names or "No data found.")


# ---------------------- MAIN ---------------------- #
if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementSystem(root)
    root.mainloop()

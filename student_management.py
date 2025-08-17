import mysql.connector
from datetime import datetime
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(
    filename='student_records.log',
    level=logging.INFO,
    format='%(asctime)s:%(levelname)s:%(message)s'
)


class StudentManagementSystem:
    def __init__(self):
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="1234",
                database="student_management"
            )
            self.cursor = self.conn.cursor()
            self.setup_database()
        except mysql.connector.Error as err:
            print(f"Error: {err}")
            logging.error(f"Database connection error: {err}")
            exit(1)

    def setup_database(self):
        """Create database and tables if they don't exist"""
        try:
            # Create database if it doesn't exist
            self.cursor.execute(
                "CREATE DATABASE IF NOT EXISTS student_management")
            self.cursor.execute("USE student_management")

            # Create students table
            create_table_query = """
            CREATE TABLE IF NOT EXISTS students (
                student_id INT PRIMARY KEY AUTO_INCREMENT,
                first_name VARCHAR(50),
                last_name VARCHAR(50),
                date_of_birth DATE,
                gender VARCHAR(20),
                email VARCHAR(100)
            )
            """
            self.cursor.execute(create_table_query)
            self.conn.commit()
        except mysql.connector.Error as err:
            print(f"Error setting up database: {err}")
            logging.error(f"Database setup error: {err}")

    def add_student(self):
        """Add a new student record"""
        try:
            # Get student details from user
            student_data = {
                'first_name': input("Enter first name: "),
                'last_name': input("Enter last name: "),
                'date_of_birth': input("Enter date of birth (YYYY-MM-DD): "),
                'gender': input("Enter gender: "),
                'email': input("Enter email: ")
            }

            # Validate date format
            try:
                datetime.strptime(student_data['date_of_birth'], '%Y-%m-%d')
            except ValueError:
                print("Invalid date format. Please use YYYY-MM-DD")
                return

            # Insert into database
            query = """
            INSERT INTO students (first_name, last_name, date_of_birth, gender, email)
            VALUES (%(first_name)s, %(last_name)s, %(date_of_birth)s, %(gender)s, %(email)s)
            """
            self.cursor.execute(query, student_data)
            self.conn.commit()

            # Log the operation
            logging.info(f"Added new student: {student_data['first_name']} {
                         student_data['last_name']}")
            print("Student added successfully!")

            # Backup to text file
            self.backup_to_file(student_data)

        except mysql.connector.Error as err:
            print(f"Error adding student: {err}")
            logging.error(f"Error adding student: {err}")

    def view_students(self):
        """View all student records"""
        try:
            self.cursor.execute("SELECT * FROM students")
            students = self.cursor.fetchall()

            if not students:
                print("\nNo students found.")
                return

            print("\nStudent Records:")
            print("-" * 80)
            print(f"{'ID':^5} | {'First Name':^15} | {'Last Name':^15} | {
                  'DOB':^12} | {'Gender':^10} | {'Email':^20}")
            print("-" * 80)

            for student in students:
                print(f"{student[0]:^5} | {student[1]:^15} | {student[2]:^15} | {
                      str(student[3]):^12} | {student[4]:^10} | {student[5]:^20}")

        except mysql.connector.Error as err:
            print(f"Error viewing students: {err}")
            logging.error(f"Error viewing students: {err}")

    def update_student(self):
        """Update student details"""
        try:
            student_id = input("Enter student ID to update: ")

            # Check if student exists
            self.cursor.execute(
                "SELECT * FROM students WHERE student_id = %s", (student_id,))
            student = self.cursor.fetchone()

            if not student:
                print("Student not found!")
                return

            print("\nCurrent student details:")
            print(f"1. First Name: {student[1]}")
            print(f"2. Last Name: {student[2]}")
            print(f"3. Date of Birth: {student[3]}")
            print(f"4. Gender: {student[4]}")
            print(f"5. Email: {student[5]}")

            field = input("\nEnter field number to update (1-5): ")
            new_value = input("Enter new value: ")

            field_mapping = {
                '1': 'first_name',
                '2': 'last_name',
                '3': 'date_of_birth',
                '4': 'gender',
                '5': 'email'
            }

            if field in field_mapping:
                query = f"UPDATE students SET {
                    field_mapping[field]} = %s WHERE student_id = %s"
                self.cursor.execute(query, (new_value, student_id))
                self.conn.commit()
                print("Student updated successfully!")
                logging.info(f"Updated student ID {student_id}: {
                             field_mapping[field]} = {new_value}")
            else:
                print("Invalid field number!")

        except mysql.connector.Error as err:
            print(f"Error updating student: {err}")
            logging.error(f"Error updating student: {err}")

    def delete_student(self):
        """Delete a student record"""
        try:
            student_id = input("Enter student ID to delete: ")

            # Check if student exists
            self.cursor.execute(
                "SELECT * FROM students WHERE student_id = %s", (student_id,))
            student = self.cursor.fetchone()

            if not student:
                print("Student not found!")
                return

            confirm = input(f"Are you sure you want to delete student {
                            student[1]} {student[2]}? (y/n): ")

            if confirm.lower() == 'y':
                self.cursor.execute(
                    "DELETE FROM students WHERE student_id = %s", (student_id,))
                self.conn.commit()
                print("Student deleted successfully!")
                logging.info(f"Deleted student ID {student_id}")
            else:
                print("Deletion cancelled.")

        except mysql.connector.Error as err:
            print(f"Error deleting student: {err}")
            logging.error(f"Error deleting student: {err}")

    def backup_to_file(self, student_data: Dict[str, Any]):
        """Backup student record to text file"""
        try:
            with open('student_backup.txt', 'a') as file:
                file.write(f"\nStudent Record ({datetime.now()}):\n")
                for key, value in student_data.items():
                    file.write(f"{key}: {value}\n")
                file.write("-" * 50)
        except IOError as err:
            print(f"Error backing up to file: {err}")
            logging.error(f"Backup error: {err}")

    def display_menu(self):
        """Display the main menu"""
        print("\nStudent Management System")
        print("1. Add Student")
        print("2. View Students")
        print("3. Update Student")
        print("4. Delete Student")
        print("5. Exit")

    def run(self):
        """Main program loop"""
        while True:
            self.display_menu()
            choice = input("\nEnter your choice (1-5): ")

            match choice:
                case "1":
                    self.add_student()
                case "2":
                    self.view_students()
                case "3":
                    self.update_student()
                case "4":
                    self.delete_student()
                case "5":
                    print("Thank you for using Student Management System!")
                    break
                case _:
                    print("Invalid choice! Please try again.")


if __name__ == "__main__":
    sms = StudentManagementSystem()
    sms.run()

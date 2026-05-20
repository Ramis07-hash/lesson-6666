import sqlite3
import time
from abc import ABC, abstractmethod
from functools import wraps
from datetime import datetime




def connect_db():
    return sqlite3.connect("academy.db")


def create_tables():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age INTEGER,
        email TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS teachers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        subject TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS courses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        teacher_name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS enrollments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        course_id INTEGER
    )
    """)

    conn.commit()
    conn.close()



def log_action(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        start = time.time()

        result = func(*args, **kwargs)

        end = time.time()

        execution_time = end - start

        with open("logs.txt", "a", encoding="utf-8") as file:

            file.write(
                f"{datetime.now()} - "
                f"{func.__name__} executed in "
                f"{execution_time:.4f} sec\n"
            )

        print(f"[LOG] {func.__name__} executed")

        return result

    return wrapper


def admin_required(func):

    @wraps(func)
    def wrapper(user, *args, **kwargs):

        if hasattr(user, "is_admin") and user.is_admin:
            return func(user, *args, **kwargs)

        print("Access denied! Admin only.")

    return wrapper


class User(ABC):

    @abstractmethod
    def login(self):
        pass


class NotificationMixin:

    def send_notification(self, message):
        print(f"[NOTIFICATION] {message}")


class LoggerMixin:

    def log(self, action):

        with open("logs.txt", "a", encoding="utf-8") as file:
            file.write(f"{datetime.now()} - {action}\n")


class Person(User):

    def __init__(self, name, age, email, password):

        self.name = name
        self._age = age
        self.__password = password
        self.email = email

    def login(self):
        print(f"{self.name} logged in successfully")

    def get_password(self):
        return self.__password

    @staticmethod
    def validate_email(email):
        return "@" in email and "." in email

    @classmethod
    def from_string(cls, data):

        name, age, email, password = data.split(",")

        return cls(
            name,
            int(age),
            email,
            password
        )

    def get_info(self):
        return f"Name: {self.name}, Age: {self._age}"


class Student(Person):

    def __init__(
        self,
        student_id,
        name,
        age,
        email,
        password
    ):

        super().__init__(
            name,
            age,
            email,
            password
        )

        self.student_id = student_id
        self.courses = []

    def enroll_course(self, course):
        self.courses.append(course)

    def get_info(self):
        return f"Student: {self.name} | ID: {self.student_id}"

    def __str__(self):
        return f"Student({self.name})"

    def __repr__(self):
        return f"Student('{self.name}', '{self.student_id}')"

    def __len__(self):
        return len(self.courses)

    def __eq__(self, other):
        return self.student_id == other.student_id



class Teacher(
    Person,
    NotificationMixin,
    LoggerMixin
):

    def __init__(
        self,
        teacher_id,
        name,
        age,
        email,
        password,
        subject
    ):

        super().__init__(
            name,
            age,
            email,
            password
        )

        self.teacher_id = teacher_id
        self.subject = subject

    def get_info(self):
        return f"Teacher: {self.name} | Subject: {self.subject}"



class Admin(Person):

    def __init__(
        self,
        admin_id,
        name,
        age,
        email,
        password
    ):

        super().__init__(
            name,
            age,
            email,
            password
        )

        self.admin_id = admin_id
        self.is_admin = True

    def get_info(self):
        return f"Admin: {self.name}"


class Course:

    def __init__(
        self,
        course_id,
        title,
        teacher_name
    ):

        self.course_id = course_id
        self.title = title
        self.teacher_name = teacher_name
        self.students = []

    def add_student(self, student):
        self.students.append(student)

    def __str__(self):
        return f"Course: {self.title}"

    def __repr__(self):
        return f"Course('{self.title}')"

    def __len__(self):
        return len(self.students)



@log_action
def add_student(name, age, email):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students(name, age, email) VALUES (?, ?, ?)",
        (name, age, email)
    )

    conn.commit()
    conn.close()


@log_action
def get_students():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    conn.close()

    return students


@admin_required
def delete_student(user, student_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    print(f"Student with ID {student_id} deleted")



create_tables()

admin = Admin(
    1,
    "Super Admin",
    30,
    "admin@gmail.com",
    "1234"
)

s1 = Student(
    1,
    "Ali",
    20,
    "ali@gmail.com",
    "1234"
)

s2 = Student(
    1,
    "Ali",
    20,
    "ali@gmail.com",
    "1234"
)

teacher = Teacher(
    1,
    "John",
    35,
    "john@gmail.com",
    "1234",
    "Python"
)

course = Course(
    1,
    "Python Backend",
    "John"
)

course.add_student(s1)
course.add_student(s2)

print(s1.get_info())

print(str(s1))

print(repr(s1))

print(s1 == s2)

print(len(course))

teacher.send_notification(
    "Lesson starts tomorrow"
)

teacher.log(
    "Teacher logged in"
)

print(teacher.get_info())

add_student(
    "Ali",
    20,
    "ali@gmail.com"
)

print(get_students())

delete_student(admin, 1)
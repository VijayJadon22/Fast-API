"""
PYDANTIC FUNDAMENTALS
"""

"""
STEP-1
PROBLEM: A normal dictionary accepts anything without any check or validation.
"""

bad_data = {"name": "", "age": "Twenty", "marks": 150, "email": "not-an-email"}
# print(bad_data)

"""
STEP-2
BASEMODEL + TYPE HINTS 
We will describe a student once, python checks every student against it.
"""

from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field


class SimpleStudent(BaseModel):
    name: str
    age: int
    marks: int
    email: str


student = SimpleStudent(name="Aarav Sharma", age=28, marks=90, email="aarav@gmail.com")
# print(student.name, student.age)


"""
STEP-3 FIELD RULES
gt greater than >
ge greater than equal to >=
lt less than <
le less than equal to <=
"""


class RuleStudent(BaseModel):
    name: str = Field(
        ..., min_length=2, max_length=50, description="Name of the student"
    )
    age: int = Field(..., gt=0, lt=30, description="Age of the student")
    marks: int = Field(..., gt=0, le=100, description="Marks of the student")
    course: str = "Python"
    phone: str | None = None


student = RuleStudent(name="Aarav Sharma", age=28, marks=98, phone="7389622322")
# print(student)

"""
STEP-4 EMAILSTR
Checks if the text really looks like an email
"""


class EmailStudent(BaseModel):
    name: str
    email: EmailStr


s = EmailStudent(name="Kabir Singh", email="kabir@gmail.com")
# print(s)

"""
STEP-5 FINAL STUDENT MODEL
1. @field_validator -> FIELD VALIDATOR 
2. computed_field -> a value pydantic calculates for us
"""


class Student(BaseModel):
    id: str = Field(..., description="ID of the student", examples=["S001"])
    name: str = Field(
        ..., description="Name of the student", min_length=2, max_length=50
    )
    age: int = Field(..., description="Age of the student", gt=0, le=30)
    marks: int = Field(..., description="Marks of the student", gt=0, le=100)
    course: str = Field("Python", max_length=50)
    email: EmailStr

    # CUSTOM RULE: Name must contain only letters and spaces
    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters and spaces.")
        return value.title()

    @field_validator("marks")
    @classmethod
    def check_pass(cls, value):
        if value < 35:
            raise ValueError("Marks must be at least 35 to pass.")
        return value

    @field_validator("course")
    @classmethod
    def check_course(cls, value):
        if value.strip() == "" or not value.replace(" ", "").isalpha():
            raise ValueError(
                "Course name cannot be empty or contain special characters."
            )
        return value

    # Computed field
    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        else:
            return "D"


student = Student(
    id="S001",
    name="Kabir singh",
    age=28,
    course="Python",
    marks=92,
    email="kabir@gmail.com",
)

# print(student)

"""
STEP-6 MODEL DUMP -> model_dump()
Turn a model back into python dictionary (so that we can save it later)
"""

print(type(student))

data = student.model_dump()
print(data)
print(type(data))

"""
STEP-7 -> Check our real data (students.json)
Every student in our file will go through our Student Model
"""

import json


with open("students.json", "r") as file:
    raw_data = json.load(file)


def check_each_record():
    students = []
    for student_id, info in raw_data.items():
        s = Student(id=student_id, **info)
        print(s)

check_each_record()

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

from pydantic import BaseModel, Field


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


student = RuleStudent(name="Aarav Sharma", age=31, marks=98, phone="7389622322")
print(student)

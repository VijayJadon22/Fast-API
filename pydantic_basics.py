"""
PYDANTIC FUNDAMENTALS
"""

"""
STEP-1
PROBLEM: A normal dictionary accepts anything without any check or validation.
"""

bad_data = {"name": "", "age": "Twenty", "marks": 150, "email": "not-an-email"}
print(bad_data)

"""
STEP-2
BASEMODEL + TYPE HINTS 
We will describe a student once, python checks every student against it.
"""

from pydantic import BaseModel


class SimpleStudent(BaseModel):
    name: str
    age: int
    marks: int
    email: str


student = SimpleStudent(name="Aarav Sharma", age=28, marks=90, email="aarav@gmail.com")
print(student.name, student.age)

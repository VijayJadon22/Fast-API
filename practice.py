from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field
from fastapi import FastAPI, HTTPException
import json

app = FastAPI()


# HELPER FUNCTION - 1
def load_data():
    with open("students.json", "r") as file:
        return json.load(file)


# HELPER FUNCTION - 2
def save_data(data):
    with open("students.json", "w") as file:
        json.dump(data, file, indent=4)  # indent=4 keeps the file readable


class Student(BaseModel):
    name: str = Field(
        ..., description="Name of the student", min_length=2, max_length=50
    )
    age: int = Field(..., description="Age of the student", gt=0, le=30)
    marks: int = Field(..., description="Marks of the student", gt=0, le=100)
    course: str = Field("Python", max_length=50)
    email: EmailStr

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


@app.post("/practice-create", status_code=201)
def create_student(student: Student):
    data = load_data()

    if student.id in data:
        raise HTTPException(
            status_code=409, detail=f"Student with ID {student.id} already exists."
        )

    data[student.id] = student.model_dump(exclude={"id", "grade"})
    save_data(data)
    return {"message": "Student created successfully", "student": student}

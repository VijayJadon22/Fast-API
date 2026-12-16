from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field, EmailStr, field_validator, computed_field
import json
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# CORS-> CROSS ORIGIN RESOURCE SHARING
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"],
)


@app.get("/")
def greet():
    return {"Hello there"}


@app.get("/about")
def hello():
    return {"message": "Hello Greetings we are learning fastapi"}


# HELPER FUNCTION - 1
def load_data():
    with open("students.json", "r") as file:
        return json.load(file)


# HELPER FUNCTION - 2
def save_data(data):
    with open("students.json", "w") as file:
        json.dump(data, file, indent=4)  # indent=4 keeps the file readable


def load_data_by_id(student_id):
    with open("students.json", "r") as file:
        return json.load(file)[student_id]


@app.get("/student")
def get_students():
    return load_data()


# Implementing Path parameter
@app.get("/students/{student_id}")
def get_student_by_id(
    student_id: str = Path(..., description="The Id of the student", example="S001"),
):
    # return load_data_by_id(student_id=student_id)
    # OR
    data = load_data()

    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student with ID: {student_id} does not exist."
        )

    return data[student_id]


# Filtering data on basis of query parameter
@app.get("/filter")
def filter_student(
    course: str = Query(
        None, description="Show only students in this course", example="Python"
    ),
):
    data = load_data()

    if course is None:
        return data
    filtered_students = {}
    for student_id, info in data.items():
        if info["course"].lower() == course.lower():
            filtered_students[student_id] = info

    return filtered_students


SORT_FIELDS = ["marks", "age", "name"]
SORT_ORDER = ["asc", "desc"]


# Implementing filtering on basis of two query parameters
@app.get("/sort")
def sort_students(
    sort_by: str = Query(
        None,
        description="The field by which students should be sorted",
        example="marks",
    ),
    order: str = Query(
        None, description="The order in which student should be sorted", example="asc"
    ),
):
    if sort_by.lower() not in SORT_FIELDS:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort_by field: {sort_by}, choose from {SORT_FIELDS}",
        )

    if order.lower() not in SORT_ORDER:
        raise HTTPException(
            status_code=404,
            detail=f"Invalid sort_order: {order}, choose from {SORT_ORDER}",
        )

    data = load_data()
    students = []

    for student_id, info in data.items():
        info["id"] = student_id
        students.append(info)

    sorted_students = sorted(
        students, key=lambda student: student[sort_by], reverse=order.lower() == "desc"
    )

    return sorted_students


# Trying to create a endpoint which implements Pagination
@app.get("/paginate")
def get_paginated_data(
    page: int = Query(1, ge=1, description="Page Number", example=1),
    limit: int = Query(
        2,
        ge=1,
        le=100,
        description="Defines the limit of data on a single page",
        example=2,
    ),
):
    data = load_data()
    students = []

    for student_id, info in data.items():
        info["id"] = student_id
        students.append(info)

    start_index = (page - 1) * limit
    end_index = start_index + limit

    paginated_students = students[start_index:end_index]
    return {
        "page": page,
        "limit": limit,
        "total_students": len(students),
        "paginated": paginated_students,
    }


# @app.get("/paginated")
# def get_paginated_data(
#     page: int = Query(1, description="Page number", example=1),
#     limit: int = Query(
#         2, description="Defines the limit of data on a single page", example=2
#     ),
# ):
#     data = load_data()
#     students = []
#     for student_id, info in data.items():
#         info["id"] = student_id
#         students.append(info)
#     start_index = (page - 1) * limit
#     end_index = start_index + limit

#     paginated_students = students[start_index:end_index]

#     return paginated_students


class Student(BaseModel):
    id: str = Field(..., description="ID of the student", examples=["S001"])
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


# ///////////////////
"""
# Starting CRUD Operations From Here

REQUEST BODY
POST-> data comes in the body from client (a JSON object sent with the request)

When a Function argument is a Pydantic Model, FastAPI reads it from the body and validates automatically.
If Bad Data -> Status Code -> 422
"""
# ///////////////////


@app.post("/create", status_code=201)
def create_students(student: Student):
    data = load_data()

    if student.id in data:
        raise HTTPException(
            status_code=409, detail=f"Student with ID {student.id} already exists."
        )

    data[student.id] = student.model_dump(exclude={"id", "grade"})

    save_data(data)
    return {"message": "Student created successfully", "student": student}


# ///////////////////////////////
# UPDATE STUDENT RECORD ROUTE
# ///////////////////////////////
class StudentUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=50)
    age: int | None = Field(None, gt=0, le=30)
    course: str | None = Field(None, max_length=50)
    marks: int | None = Field(None, ge=35, le=100)
    email: EmailStr | None = None


@app.put("/update/{student_id}")
def update_student(
    student_update: StudentUpdate,
    student_id: str = Path(
        ..., description="Id of the student to be created", example="S001"
    ),
):
    data = load_data()  # load the data

    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student with ID: {student_id} does not exists."
        )

    # STEP-1 The Original student dictionary
    existing_student = data[student_id]

    # STEP-2 The Updated student dictionary
    update_student = student_update.model_dump(exclude_unset=True)

    # STEP-3 Copy the new/ updated values in front of the keys
    for key, value in update_student.items():
        existing_student[key] = value

    # STEP-4 Check the final student again
    student = Student(id=student_id, **existing_student)

    data[student_id] = student.model_dump(exclude=["id", "grade"])
    save_data(data)

    return {"message": "Student Updated Successfully", "student": data[student_id]}


# ///////////////////////////////
# DELETE STUDENT RECORD ROUTE
# ///////////////////////////////


@app.delete("/delete/{student_id}")
def delete_student(
    student_id: str = Path(
        ..., description="ID of the student to be deleted.", example="S001"
    ),
):
    data = load_data()
    if student_id not in data:
        raise HTTPException(
            status_code=404, detail=f"Student ID: {student_id} does not exist."
        )

    del data[student_id]

    save_data(data)

    return {"message": f"Student {student_id} deleted successfully."}

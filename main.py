from fastapi import FastAPI, HTTPException, Path, Query
import json

app = FastAPI()


@app.get("/")
def greet():
    return {"Hello there"}


@app.get("/about")
def hello():
    return {"message": "Hello Greetings we are learning fastapi"}


def load_data():
    with open("students.json", "r") as file:
        return json.load(file)


def load_data_by_id(student_id):
    with open("students.json", "r") as file:
        return json.load(file)[student_id]


@app.get("/students")
def get_students():
    return load_data()


# Implementing Path parameter
@app.get("/student/{student_id}")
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

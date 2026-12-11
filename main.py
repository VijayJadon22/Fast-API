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

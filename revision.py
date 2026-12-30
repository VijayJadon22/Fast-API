from fastapi import FastAPI
import json

app = FastAPI()


# HELPER FUNCTION - 1 - LOAD DATA
def load_data():
    with open("students.json", "r") as file:
        return json.load(file)


@app.get("/")
def home():
    return {"message": "Student Management API is live & running"}


@app.get("/students")
def get_students():
    students = load_data()
    return {"status": "success", "students": students}


@app.get("/students/{student_id}")
def get_student(student_id: str):
    students = load_data()
    if student_id not in students:
        return {"message": "Student not found"}
    return {"Status": "Success", "student": {**students[student_id], "id": student_id}}

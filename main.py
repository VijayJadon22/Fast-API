from fastapi import FastAPI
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
def get_student_by_id(student_id):
    # return load_data_by_id(student_id=student_id)
    # OR
    data = load_data()
    return data[student_id]

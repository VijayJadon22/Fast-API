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

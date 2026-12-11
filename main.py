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


@app.get("/students")
def get_students():
    return load_data()

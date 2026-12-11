from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def greet():
    return {"Hello there"}


@app.get("/about")
def hello():
    return {"message": "Hello Greetings we are learning fastapi"}

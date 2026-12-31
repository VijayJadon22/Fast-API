from fastapi import FastAPI, Path, HTTPException, Query
import json
import math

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


# //////////// #
# REVISING - PATH PARAMETER
# //////////// #
@app.get("/students/{student_id}")
def get_student(
    student_id: str = Path(
        ..., description="Id of the student want to be fetched", example="S001"
    ),
):
    students = load_data()
    if student_id not in students:
        raise HTTPException(
            status_code=404, detail=f"Student with ID: {student_id} does not exist."
        )
    return {"status": "Success", "student": {**students[student_id], "id": student_id}}


# //////////////////////// #
# REVISING - QUERY PARAMETER
# //////////////////////// #


# @app.get("/filter")
# def filter_student(
#     course: str = Query(
#         None,
#         description="Show only students in this course",
#         example="Python",
#     ),
# ):
#     data = load_data()

#     if course is None:
#         return data

#     filtered_students = {}

#     for student_id, info in data.items():
#         if info["course"].lower() == course.lower():
#             filtered_students[student_id] = info

#     if filtered_students:
#         return {"status": "success", "students": filtered_students}
#     else:
#         return {"status": "success", "students": {}}


# //////////////////////// #
# Express ~ JAVASCRIPT Equivalent of the API
# //////////////////////// #
"""
/* JAVASCRIPT Equivalent of the API */

app.get("/filter",(req,res)=>{
    const {course}=req.query;
    const data=load_data();

    if (!course){
        return res.json(data);
    }

    const filteredStudents={};

    for (const [student_id,info] of Object.entries(data)){
        if(info.course.toLowerCase()===course.toLowerCase()){
            filteredStudents[student_id]=info;
        }
    }
    return res.json(filteredStudents);
})
"""

# //////////////////////// #
# REVISING - MULTIPLE QUERY PARAMETER
# //////////////////////// #


@app.get("/filter")
def filter_student(
    course: str = Query(
        None,
        description="Show only students in this course",
        example="Python",
    ),
    age: int = Query(
        None, description="Age of the students to be filtered above", example=25
    ),
):
    data = load_data()
    if course is None and age is None:
        return {"status": "success", "students": data}

    filtered_students = {}

    for student_id, info in data.items():
        if course is not None and info["course"].lower() != course.lower():
            continue

        if age is not None and info["age"] < age:
            continue

        filtered_students[student_id] = info

    return {"status": "success", "students": filtered_students}


# //////////////////////// #
# SORTING - MULTIPLE QUERY PARAMETER
# //////////////////////// #


@app.get("/sort")
def sort_students(
    sort_by: str = Query(
        "marks", description="Key by which sorting needs to be done", example="marks"
    ),
    order: str = Query("asc", description="Order of sorting", example="desc"),
):
    data = load_data()

    SORT_FIELDS = ["marks", "age", "name"]
    SORT_ORDER = ["asc", "desc"]

    if sort_by.lower() not in SORT_FIELDS:
        raise HTTPException(status_code=400, detail="Invalid sorting field")

    if order.lower() not in SORT_ORDER:
        raise HTTPException(status_code=400, detail="Invalid sorting order")

    student_dict = {}

    for student_id, info in data.items():
        student_dict[student_id] = {"id": student_id, **info}

    student_list = list(student_dict.values())  # as sorting works on list

    sorted_list = sorted(
        student_list,
        key=lambda student: student[sort_by.lower()],
        reverse=order.lower() == "desc",
    )

    sorted_dict = {}

    for student in sorted_list:
        student_id = student.pop("id")
        sorted_dict[student_id] = student

    return {"status": "success", "students": sorted_dict}


# //////////////////////// #
# PAGINATION - MULTIPLE QUERY PARAMETER
# //////////////////////// #


@app.get("/paginate")
def paginate_student(
    page: int = Query(
        1, ge=1, le=100, description="Page number which user wants to see", examples=[2]
    ),
    limit: int = Query(
        3, ge=1, le=100, description="Limit of students per page", examples=[3]
    ),
):
    data = load_data()

    student_dict = {}
    for student_id, info in data.items():
        student_dict[student_id] = {"id": student_id, **info}

    student_list = list(student_dict.values())

    start_index = (page - 1) * limit
    end_index = start_index + limit

    paginated_students_list = student_list[start_index:end_index]

    return {
        "status": "success",
        "page": page,
        "limit": limit,
        "total_students": len(student_list),
        "total_pages": math.ceil(len(student_list) / limit),
        "students": paginated_students_list,
    }


# //////////////////////// #
# SEARCH - MULTIPLE QUERY PARAMETER
# //////////////////////// #


@app.get("/student/search")
def search_keyword(
    keyword: str | None = Query(
        None, description="Keyword that needs to be searched", examples=["GMAIL"]
    ),
):
    data = load_data()

    if keyword is None:
        return {"status": "success", "students": data}

    keyword = keyword.strip().lower()

    if keyword == "":
        raise HTTPException(status_code=400, detail="Invalid input")

    matching_students = {}

    for student_id, info in data.items():
        if keyword in info["name"].lower() or keyword in info["email"].lower():
            matching_students[student_id] = {"id": student_id, **info}

    return {"status": "success", "students": list(matching_students.values())}


# //////////////////////// #
# Combining API operations
# - Filtering students by course and age.
# - Sorting students by marks, age or name.
# - Searching students by name or email.
# - Paginating student records.
# //////////////////////// #


@app.get("/students/browse")
def combine_api(
    course: str | None = Query(
        None, description="Name of the course", examples=["JAVA"]
    ),
    sort_by: str | None = Query(
        None,
        description="Field by which sorting needs to be done",
        examples=["marks", "age", "name"],
    ),
    order: str = Query(
        "asc",
        description="Order which is descending or ascending",
        examples=["asc", "desc"],
    ),
    page: int = Query(1, description="The page which user wants", examples=[1]),
    limit: int = Query(3, description="Limit of students on 1 page", examples=[3]),
):
    data = load_data()

    start_index = (page - 1) * limit
    end_index = start_index + limit

    students_dict = {}

    if course is None and sort_by is None:
        for student_id, info in data.items():
            students_dict[student_id] = {"id": student_id, **info}

        students_list = list(students_dict.values())
        ordered_students = sorted(
            students_list,
            key=lambda student: student["marks"],
            reverse=order == "asc",
        )

        sliced_students = ordered_students[start_index:end_index]

        return {"status": "success", "students": sliced_students}

    COURSES = ["java", "web development", "fastapi", "data science", "django"]
    SORT_BY = ["marks", "age", "name"]
    ORDER = ["asc", "desc"]

    if course is None and sort_by is not None:
        if sort_by.strip().lower() not in SORT_BY:
            raise HTTPException(status_code=400, detail="Invalid sort_by field")

        for student_id, info in data.items():
            students_dict[student_id] = {"id": student_id, **info}

        students_list = list(students_dict.values())
        ordered_students = sorted(
            students_list,
            key=lambda student: student[sort_by.lower()],
            reverse=order.lower == "asc",
        )

        sliced_students = ordered_students[start_index:end_index]

        return {"status": "success", "students": sliced_students}

    if sort_by is None and course is not None:
        if course.strip().lower() not in COURSES:
            raise HTTPException(status_code=400, detail="Invalid course field")

        for student_id, info in data.items():
            if info["course"].lower() == course.strip().lower():
                students_dict[student_id] = {"id": student_id, **info}

        students_list = list(students_dict.values())

        ordered_students = sorted(
            students_list,
            key=lambda student: student["marks"],
            reverse=order.lower() == "asc",
        )
        sliced_students = ordered_students[start_index:end_index]

        return {"status": "success", "students": sliced_students}

    if course.strip().lower() not in COURSES:
        raise HTTPException(status_code=400, detail="Invalid course field")

    if sort_by.strip().lower() not in SORT_BY:
        raise HTTPException(status_code=400, detail="Invalid sort_by field")

    for student_id, info in data.items():
        if info["course"].lower() == course.strip().lower():
            students_dict[student_id] = {"id": student_id, **info}

    students_list = list(students_dict.values())

    ordered_students = sorted(
        students_list,
        key=lambda student: student[sort_by.lower()],
        reverse=order.lower() == "asc",
    )
    sliced_students = ordered_students[start_index:end_index]

    return {"status": "success", "students": sliced_students}

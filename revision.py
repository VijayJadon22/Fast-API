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
def browse_students(
    course: str | None = Query(
        None,
        description="Filter students by course",
        examples=["JAVA"],
    ),
    keyword: str | None = Query(
        None,
        description="Search by student name or email",
        examples=["Aarav"],
    ),
    sort_by: str = Query(
        "marks",
        description="Field used for sorting",
        examples=["marks", "age", "name"],
    ),
    order: str = Query(
        "asc",
        description="Sorting order",
        examples=["asc", "desc"],
    ),
    page: int = Query(
        1, ge=1, le=100, description="The page which user wants", examples=[1]
    ),
    limit: int = Query(
        3, ge=1, le=10, description="Limit of students on 1 page", examples=[3]
    ),
):
    data = load_data()

    # 1. Normalize query parameters
    course = course.strip().lower() if course else None
    keyword = keyword.strip().lower() if keyword else None
    sort_by = sort_by.strip().lower()
    order = order.strip().lower()

    # 2. Validate query parameters
    valid_courses = {
        "java",
        "web development",
        "fastapi",
        "data science",
        "django",
    }
    valid_sort_fields = {"marks", "age", "name"}
    valid_orders = {"asc", "desc"}

    if course is not None and course not in valid_courses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid course: {course}",
        )

    if sort_by not in valid_sort_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid sort_by: {sort_by}",
        )

    if order not in valid_orders:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid sorting order: {order}",
        )

    # 3. Convert dictionary into a list
    students = [{"id": student_id, **info} for student_id, info in data.items()]

    # 4. Filter students
    if course is not None:
        students = [
            student for student in students if student["course"].lower() == course
        ]

    # 5. Search students
    if keyword:
        students = [
            student
            for student in students
            if keyword in student["name"].lower() or keyword in student["email"].lower()
        ]

    # 6. Sort students
    students = sorted(
        students,
        key=lambda student: student[sort_by],
        reverse=(order == "desc"),
    )

    # 7. Calculate totals before pagination
    total_students = len(students)
    total_pages = math.ceil(len(students) / limit)

    # 8. Paginate
    start_index = (page - 1) * limit
    end_index = start_index + limit

    paginated_students = students[start_index:end_index]

    # 9. Return response
    return {
        "status": "success",
        "total_students": total_students,
        "total_pages": total_pages,
        "page": page,
        "limit": limit,
        "students": paginated_students,
    }

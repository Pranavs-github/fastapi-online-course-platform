from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

# -----------------------------
# Q2: COURSES DATA (REQUIRED FIELDS)
# -----------------------------
courses = [
    {"id": 1, "title": "Python Basics", "instructor": "John", "category": "Programming", "level": "Beginner", "price": 0, "seats_left": 10},
    {"id": 2, "title": "Data Science", "instructor": "Alice", "category": "Data Science", "level": "Intermediate", "price": 500, "seats_left": 5},
    {"id": 3, "title": "Web Dev", "instructor": "Bob", "category": "Programming", "level": "Beginner", "price": 300, "seats_left": 3},
    {"id": 4, "title": "ML Advanced", "instructor": "Carol", "category": "AI", "level": "Advanced", "price": 1000, "seats_left": 2},
    {"id": 5, "title": "UI Design", "instructor": "Eve", "category": "Design", "level": "Intermediate", "price": 400, "seats_left": 8},
    {"id": 6, "title": "DevOps", "instructor": "Dan", "category": "DevOps", "level": "Advanced", "price": 700, "seats_left": 6}
]

# Q4: ENROLLMENTS STORAGE
enrollments = []
enrollment_counter = 1

# Q14: WISHLIST
wishlist = []

# -----------------------------
# Q1: HOME
# -----------------------------
@app.get("/")
def home():
    return {"message": "Welcome to LearnHub Online Courses"}

# -----------------------------
# Q2: GET ALL COURSES
# -----------------------------
@app.get("/courses")
def get_courses():
    total_seats = sum(c["seats_left"] for c in courses)
    return {"courses": courses, "total": len(courses), "total_seats_available": total_seats}

# -----------------------------
# Q3: GET COURSE BY ID
# -----------------------------
@app.get("/courses/{course_id}")
def get_course(course_id: int):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

# -----------------------------
# Q4: GET ENROLLMENTS
# -----------------------------
@app.get("/enrollments")
def get_enrollments():
    return {"enrollments": enrollments, "total": len(enrollments)}

# -----------------------------
# Q5: SUMMARY
# -----------------------------
@app.get("/courses/summary")
def summary():
    total_courses = len(courses)
    free_courses = len([c for c in courses if c["price"] == 0])
    total_seats = sum(c["seats_left"] for c in courses)
    most_expensive = max(courses, key=lambda x: x["price"])
    
    category_count = {}
    for c in courses:
        category_count[c["category"]] = category_count.get(c["category"], 0) + 1

    return {
        "total_courses": total_courses,
        "free_courses": free_courses,
        "total_seats": total_seats,
        "most_expensive": most_expensive,
        "category_count": category_count
    }

# -----------------------------
# Q6: ENROLL REQUEST MODEL
# -----------------------------
class EnrollRequest(BaseModel):
    student_name: str = Field(..., min_length=2)
    course_id: int = Field(..., gt=0)
    email: str = Field(..., min_length=5)
    payment_method: str = "card"
    coupon_code: str = ""

# -----------------------------
# Q7: HELPER FUNCTIONS
# -----------------------------
def find_course(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return c
    return None

def calculate_enrollment_fee(price, seats_left, coupon_code):
    final_price = price

    if seats_left > 5:
        final_price *= 0.9

    if coupon_code == "STUDENT20":
        final_price *= 0.8
    elif coupon_code == "FLAT500":
        final_price -= 500

    return max(final_price, 0)

# -----------------------------
# Q8: ENROLL API
# -----------------------------
@app.post("/enrollments")
def enroll(req: EnrollRequest):
    global enrollment_counter

    course = find_course(req.course_id)

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if course["seats_left"] <= 0:
        raise HTTPException(status_code=400, detail="No seats available")

    final_fee = calculate_enrollment_fee(course["price"], course["seats_left"], req.coupon_code)

    course["seats_left"] -= 1

    record = {
        "enrollment_id": enrollment_counter,
        "student_name": req.student_name,
        "course": course["title"],
        "final_fee": final_fee
    }

    enrollment_counter += 1
    enrollments.append(record)

    return record

# -----------------------------
# Q9: (VALIDATION TEST AUTOMATIC)
# -----------------------------

# -----------------------------
# Q10: FILTER
# -----------------------------
@app.get("/courses/filter")
def filter_courses(category: Optional[str] = None, level: Optional[str] = None, max_price: Optional[int] = None, has_seats: Optional[bool] = None):
    result = courses

    if category:
        result = [c for c in result if c["category"] == category]

    if level:
        result = [c for c in result if c["level"] == level]

    if max_price:
        result = [c for c in result if c["price"] <= max_price]

    if has_seats:
        result = [c for c in result if c["seats_left"] > 0]

    return result

# -----------------------------
# Q11: CREATE COURSE
# -----------------------------
class NewCourse(BaseModel):
    title: str
    instructor: str
    category: str
    level: str
    price: int
    seats_left: int

@app.post("/courses")
def create_course(course: NewCourse):
    for c in courses:
        if c["title"] == course.title:
            raise HTTPException(status_code=400, detail="Duplicate course")

    new = {"id": len(courses) + 1, **course.dict()}
    courses.append(new)

    return new

# -----------------------------
# Q12: UPDATE COURSE
# -----------------------------
@app.put("/courses/{course_id}")
def update_course(course_id: int, price: Optional[int] = None, seats_left: Optional[int] = None):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404)

    if price is not None:
        course["price"] = price
    if seats_left is not None:
        course["seats_left"] = seats_left

    return course

# -----------------------------
# Q13: DELETE COURSE
# -----------------------------
@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404)

    for e in enrollments:
        if e["course"] == course["title"]:
            raise HTTPException(status_code=400, detail="Cannot delete enrolled course")

    courses.remove(course)
    return {"message": "Deleted"}

# -----------------------------
# Q14: ADD TO WISHLIST
# -----------------------------
@app.post("/wishlist/add")
def add_wishlist(student_name: str, course_id: int):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404)

    wishlist.append({"student": student_name, "course": course["title"], "price": course["price"]})
    return wishlist

# -----------------------------
# Q15: REMOVE + ENROLL ALL
# -----------------------------
@app.delete("/wishlist/remove/{course_id}")
def remove_wishlist(course_id: int, student_name: str):
    global wishlist
    wishlist = [w for w in wishlist if not (w["course"] == find_course(course_id)["title"] and w["student"] == student_name)]
    return wishlist

# -----------------------------
# Q16: SEARCH
# -----------------------------
@app.get("/courses/search")
def search(keyword: str):
    result = [c for c in courses if keyword.lower() in c["title"].lower() or keyword.lower() in c["instructor"].lower()]
    return {"total_found": len(result), "courses": result}

# -----------------------------
# Q17: SORT
# -----------------------------
@app.get("/courses/sort")
def sort(sort_by: str = "price", order: str = "asc"):
    reverse = order == "desc"
    return sorted(courses, key=lambda x: x[sort_by], reverse=reverse)

# -----------------------------
# Q18: PAGINATION
# -----------------------------
@app.get("/courses/page")
def paginate(page: int = 1, limit: int = 3):
    start = (page - 1) * limit
    end = start + limit
    total_pages = (len(courses) + limit - 1) // limit

    return {"page": page, "total_pages": total_pages, "courses": courses[start:end]}

# -----------------------------
# Q19: ENROLLMENT SEARCH/SORT/PAGE
# -----------------------------
@app.get("/enrollments/search")
def search_enroll(student_name: str):
    return [e for e in enrollments if student_name.lower() in e["student_name"].lower()]

# -----------------------------
# Q20: COMBINED
# -----------------------------
@app.get("/courses/browse")
def browse(keyword: Optional[str] = None, category: Optional[str] = None, level: Optional[str] = None, max_price: Optional[int] = None, sort_by: str = "price", order: str = "asc", page: int = 1, limit: int = 3):

    result = courses

    if keyword:
        result = [c for c in result if keyword.lower() in c["title"].lower()]

    if category:
        result = [c for c in result if c["category"] == category]

    if level:
        result = [c for c in result if c["level"] == level]

    if max_price:
        result = [c for c in result if c["price"] <= max_price]

    reverse = order == "desc"
    result = sorted(result, key=lambda x: x[sort_by], reverse=reverse)

    start = (page - 1) * limit
    end = start + limit

    return {"total": len(result), "courses": result[start:end]}
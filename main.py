from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Tuple

app = FastAPI(title="Edulite Track API", version="2.0")

# ===== Models =====


class User(BaseModel):
    id: int
    name: str
    email: str


class Course(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    tags: List[str] = []


class Enrollment(BaseModel):
    user_id: int
    course_id: int
    completed: bool = False


# ===== Databases (in-memory) =====
users_db: Dict[int, User] = {}
courses_db: Dict[int, Course] = {}
enrollments_db: Dict[Tuple[int, int], Enrollment] = {}

# ===== Users =====


@app.post("/users")
def create_user(user: User):
    if user.id in users_db:
        raise HTTPException(status_code=400, detail="User ID already exists")
    users_db[user.id] = user
    return user


@app.get("/users")
def get_users():
    return list(users_db.values())

# ===== Courses =====


@app.post("/courses")
def create_course(course: Course):
    if course.id in courses_db:
        raise HTTPException(status_code=400, detail="Course ID already exists")
    courses_db[course.id] = course
    return course


@app.get("/courses")
def get_courses():
    return list(courses_db.values())

# ===== Enrollments =====


@app.post("/enrollments")
def create_enrollment(enrollment: Enrollment):
    if enrollment.user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    if enrollment.course_id not in courses_db:
        raise HTTPException(status_code=404, detail="Course not found")
    key = (enrollment.user_id, enrollment.course_id)
    if key in enrollments_db:
        raise HTTPException(status_code=400, detail="Already enrolled")
    enrollments_db[key] = enrollment
    return enrollment


@app.get("/enrollments")
def get_all_enrollments():
    return list(enrollments_db.values())


@app.get("/analytics/{user_id}")
def user_progress(user_id: int):
    user_enrollments = [
        e for k, e in enrollments_db.items() if k[0] == user_id]
    if not user_enrollments:
        return {"progress_percent": 0, "completed": 0, "total": 0}
    completed = sum(e.completed for e in user_enrollments)
    total = len(user_enrollments)
    percent = round((completed / total) * 100, 2)
    return {"progress_percent": percent, "completed": completed, "total": total}

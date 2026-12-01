from fastapi import APIRouter, HTTPException
import pandas as pd

from models import StudentIn

router = APIRouter()

df = pd.read_csv("data/students.csv")


@router.get("/students")
def get_students():
    return df.to_dict(orient="records")


@router.get("/students/{id}")
def get_student(id: int):

    result = df[df["id"] == id]

    if result.empty:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return result.to_dict(orient="records")[0]


@router.post("/students")
def add_student(student: StudentIn):

    global df

    # Check if student ID already exists
    if student.id in df["id"].values:
        raise HTTPException(
            status_code=409,
            detail="Student ID already exists"
        )

    new_student = student.model_dump()

    df = pd.concat(
        [df, pd.DataFrame([new_student])],
        ignore_index=True
    )

    return {
        "message": "Student added successfully",
        "student": new_student
    }
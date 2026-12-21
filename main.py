import mysql.connector
from fastapi import FastAPI ,HTTPException
from pydantic import BaseModel

app = FastAPI()

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="San_0913",
        database="student_db"
    )

    return connection

@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}

@app.get("/health")
def health_check():
  try:
    connection = get_db_connection()
    if connection.is_connected():
      connection.close()
      return {
          "status": "healthy",
          "message": "SQL is running successfully"
      }
  except mysql.connector.Error as error:
        return {
            "status": "error",
            "message": str(error)
        }

class Student(BaseModel):
   name:str
   email:str
   course:str

@app.post("/students",status_code=201)
def create_students(student:Student):
   connection = get_db_connection()
   cursor = connection.cursor()

   query = """
      insert into students (name,email,course)
      values(%s,%s,%s)
      """
   values = (
      student.name,
      student.email,
      student.course
   )

   cursor.execute(query,values)
   connection.commit()
   student_id = cursor.lastrowid

   cursor.close()
   connection.close()

   return {
        "message": "Student created successfully",
        "student_id": student_id
    }

@app.get("/students")
def get_students():
   connection = get_db_connection()
   cursor = connection.cursor(dictionary = True)

   query = "select * from students"

   cursor.execute(query)
   students = cursor.fetchall()
   cursor.close()
   connection.close()

   return{
      "students":students
   }

@app.get("/students/{student_id}")
def get_students(student_id : int):
   connection = get_db_connection()
   cursor = connection.cursor(dictionary = True)

   query = "select * from students where id = %s"

   cursor.execute(query,(student_id,))
   student = cursor.fetchone()
   cursor.close()
   connection.close()

   if student is None:
      raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
      
   return student

@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        update students
        set name = %s, email = %s, course = %s
        where id = %s
    """

    values = (
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query, values)

    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student updated successfully"
    }

@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "delete from students where id = %s"

    cursor.execute(query, (student_id,))

    connection.commit()

    deleted_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully"
    }
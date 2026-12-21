import mysql.connector
from fastapi import FastAPI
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
def get_students(student:Student):
   connection = get_db_connection()
   cursor = connection.cursor(dictionary = True)

   query = "select * from students"

   cursor.execute(query)
   students = cursor.fetchall()
   cursor.close()
   connection.close()

   return{
      "students":student
   }

   
import mysql.connector
from mysql.connector import Error
import os

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "Eternal_Flame"
DB_NAME = "gamified_quiz"

def get_connection():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )

        if conn.is_connected():
            print("Connection connected successfully ")
        else:
            raise Exception("Database connection failed")

    except Error as e:
        raise Exception(f"MySQL Connection Error: {str(e)}")


print("hello")
print(get_connection())

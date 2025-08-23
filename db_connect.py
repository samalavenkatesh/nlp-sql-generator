import pymysql

def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="venky413",
        database="sales_db"
    )
print("Database connected")
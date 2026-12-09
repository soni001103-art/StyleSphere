import mysql.connector
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sonig@03",
        database="stylesphere"
    )
    return connection
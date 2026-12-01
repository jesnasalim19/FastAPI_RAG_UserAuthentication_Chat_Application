import sqlite3

DATABASE_NAME = "users.db"

def get_connection():
    connection = sqlite3.connect(
       DATABASE_NAME 
    )
    connection.row_factory = sqlite3.Row
    return connection

def create_users_table():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        create table if not exists users(
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        username TEXT UNIQUE NOT NULL, 
        password TEXT NOT NULL)
        """
    )
    connection.commit()
    connection.close()

def create_user(username,password):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            insert into users (username,password)
            values (?,?)
            """,
            (username,password)
        )
        connection.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
      connection.close()

def get_user(username):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        select * from users where
        username = ?
        """,
        (username,)
    )
    user = cursor.fetchone()
    connection.close()
    return user



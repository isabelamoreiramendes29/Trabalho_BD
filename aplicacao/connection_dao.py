import os

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "root"),
    "database": os.getenv("DB_NAME", "farmacia"),
}


def get_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Erro ao conectar ao MySQL: {e}")
    return None


def close_connection(connection, cursor=None):
    if cursor:
        cursor.close()
    if connection and connection.is_connected():
        connection.close()


def consultar(sql, parametros=()):
    conn = get_connection()
    if conn is None:
        return []
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, parametros)
        return cursor.fetchall()
    except Error as e:
        print(f"Erro na consulta: {e.msg}")
        return []
    finally:
        close_connection(conn, cursor)


def executar(sql, parametros=()):
    conn = get_connection()
    if conn is None:
        return -1
    cursor = conn.cursor()
    try:
        cursor.execute(sql, parametros)
        conn.commit()
        return cursor.rowcount
    except Error as e:
        conn.rollback()
        print(f"Erro ao executar: {e.msg}")
        return -1
    finally:
        close_connection(conn, cursor)
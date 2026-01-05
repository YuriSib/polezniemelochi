import psycopg
from PM.config import DB_NAME, DB_USERNAME, DB_PASSWORD, HOST, PORT


def get_tables():
    with psycopg.connect(f"dbname={DB_NAME} user={DB_USERNAME} password={DB_PASSWORD} host={HOST} port={PORT}") as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
            tables = cursor.fetchall()

            return [table[0] for table in tables]


if __name__ == "__main__":
    print(get_tables())

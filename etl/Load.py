import os, logging
import psycopg
from dotenv import load_dotenv

def create_connection():
    load_dotenv()
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")

    try:
        return psycopg.connect(host=db_host, port=db_port, user=db_user, password=db_password, dbname=db_name )
    except Exception as e:
        logging.error(f'Error connecting to the Postgresql Server database: {e}')


#Create the database connection here.
connection = create_connection()
if connection:
    logging.info(f'Connected to the Postgresql Server database')
    print("Connected to the Postgresql Server database")


#Verify our connection by checking the tables that are in the database.
cursor = connection.cursor()
cursor.execute("""SELECT table_name FROM information_schema.tables
       WHERE table_schema = 'public'""")
for table in cursor.fetchall():
    print(table)


#Load body, tables are already created as per the schema.sql that we have.
#Just need to import the csv files into the tables.
#Tryint to import the first table's data.
sql1 = '''copy stocks(ticker, is_compliant)
FROM STDIN
DELIMITER ','
CSV HEADER;'''

with connection:
    with connection.cursor() as cur:
        cur.execute(sql1)



# with cursor.copy('COPY stocks(ticker, is_compliant) FROM STDIN') as copy:
#     copy.write_row()

sql2 = '''select * from stocks;'''
cursor.execute(sql2)
for i in cursor.fetchall():
    print(i)

connection.commit()
connection.close()





connection.close()
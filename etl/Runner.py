import os, logging
import psycopg
from dotenv import load_dotenv
from pathlib import Path
import re
import sys
import subprocess


#Read the file in.
data = Path(__file__).resolve().parent.parent / 'sql' / "Tests.sql"
reconcile_path = Path(__file__).resolve().parent.parent / 'etl' / "Reconcile.py"
sql_text = data.read_text()
sql_text = sql_text.strip()
cleaned_text = sql_text.split(";")
cleaned_text = cleaned_text[:len(cleaned_text)-1]
print(len(cleaned_text))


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


connection.autocommit = True
cursor = connection.cursor()
fail_count = 0
pass_count = 0

with connection:
    with cursor:
        for i in range(len(cleaned_text)):
            try:

                query = cleaned_text[i]
                pattern = r'--.*'
                substring = re.findall(pattern, query)
                print(substring)

                cursor.execute(query)
                result = cursor.fetchall()


                if len(result) > 0:
                    print('FAIL')
                    fail_count += 1
                else:
                    print('PASS')
                    pass_count += 1
            except psycopg.Error as e:
                print('Script broken', e)
                sys.exit(1)
    print("Pass count ", pass_count)
    print("Fail count ", fail_count)


    independent_run = subprocess.run([sys.executable, reconcile_path], cwd = reconcile_path.parent, capture_output=True)
    print('Output: ', independent_run.stdout.decode('utf-8'))
    print('Return code: ', independent_run.returncode)


    if fail_count > 0 or independent_run.returncode != 0:
        print('An error was detected either in the sql tests or the independent run.')
        sys.exit(1)


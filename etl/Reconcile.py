import pandas as pd
import datetime as dt
import numpy as np
import psycopg
from dotenv import load_dotenv
import os, logging


#Pick 3 dates to independently check if our SQL calculations and pipeline are all correct.
#The dates however cannot be weekends.
d1 = dt.datetime(2017,5,25)
d2 = dt.datetime(2020,3,17)
d3 = dt.datetime(2022,10,18)


#First we create the connection we need, then we load the data in from our view.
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

cursor = connection.cursor()

with connection:
    with cursor:
        cursor.execute('''SELECT * from portfolio_returns WHERE universe = 'Conventional';   ''')
        columns_conv = [column[0] for column in cursor.description]

        view_df_conv = pd.DataFrame.from_records(cursor.fetchall())
        view_df_conv.columns = columns_conv

        cursor.execute('''SELECT * from portfolio_returns WHERE universe = 'Shariah';   ''')
        columns_shar = [column[0] for column in cursor.description]

        view_df_shar = pd.DataFrame.from_records(cursor.fetchall())
        view_df_shar.columns = columns_shar


view_df_conv['date'] =pd.to_datetime(view_df_conv['date'], format='%Y-%m-%d')
view_df_shar['date'] =pd.to_datetime(view_df_shar['date'], format='%Y-%m-%d')


view_conv_1 = view_df_conv.loc[ (view_df_conv['date'] == d1), ['agg_simple_return']]
view_conv_2 = view_df_conv.loc[ (view_df_conv['date'] == d2), ['agg_simple_return']]
view_conv_3 = view_df_conv.loc[ (view_df_conv['date'] == d3), ['agg_simple_return']]


db = pd.read_csv('./raw/sp500_cleaned_returns_final.csv')
db['Unnamed: 0'] =pd.to_datetime(db['Unnamed: 0'], format='%Y-%m-%d')


#Our row data, extracted. (Only for the conventional universe.)
c1 = db.loc[ (db['Unnamed: 0'] == d1) ]
c2 = db.loc[ (db['Unnamed: 0'] == d2) ]
c3 = db.loc[ (db['Unnamed: 0'] == d3) ]

#Computed means from the dataframe (Conventional)
mean_conv_1 = np.mean(np.exp(c1.iloc[:,1:])) - 1
mean_conv_2 = np.mean(np.exp(c2.iloc[:,1:])) - 1
mean_conv_3 = np.mean(np.exp(c3.iloc[:,1:])) - 1


#Now we do the Shariah part.
view_shar_1 = view_df_shar.loc[ (view_df_shar['date'] == d1), ['agg_simple_return']]
view_shar_2 = view_df_shar.loc[ (view_df_shar['date'] == d2), ['agg_simple_return']]
view_shar_3 = view_df_shar.loc[ (view_df_shar['date'] == d3), ['agg_simple_return']]

flag = pd.read_csv('./raw/TidalFG_Holdings_SPUS.csv')
tickers = flag['StockTicker']

c1_s = c1.loc[:, c1.columns.isin(tickers)]
c2_s = c2.loc[:, c2.columns.isin(tickers)]
c3_s = c3.loc[:, c3.columns.isin(tickers)]

mean_shar_1 = np.mean(np.exp(c1_s.iloc[:,:])) - 1
mean_shar_2 = np.mean(np.exp(c2_s.iloc[:,:])) - 1
mean_shar_3 = np.mean(np.exp(c3_s.iloc[:,:])) - 1

#Our final comparisons
u = (np.isclose(mean_conv_1, view_conv_1, rtol=1e-09, atol=1e-12))
v = (np.isclose(mean_conv_2, view_conv_2, rtol=1e-09, atol=1e-12))
w = (np.isclose(mean_conv_3, view_conv_3, rtol=1e-09, atol=1e-12))
x = (np.isclose(mean_shar_1, view_shar_1, rtol=1e-09, atol=1e-12))
y = (np.isclose(mean_shar_2, view_shar_2, rtol=1e-09, atol=1e-12))
z = (np.isclose(mean_shar_3, view_shar_3, rtol=1e-09, atol=1e-12))

list_values = [u,v,w,x,y,z]

if all(list_values):
    print('All values pass within a range of tolerance.')
else:
    print('Pass failed, program terminated')
    exit(1)

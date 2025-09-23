import mysql.connector
from mysql.connector import errorcode
import pandas as pd
from configs import mysql_configs
import datetime

def create_mysql_engine(db):

    try:
        cnx = mysql.connector.connect(user=mysql_configs['user'], 
                                      password=mysql_configs['password'],
                                      host=mysql_configs['host'],
                                      database=db)
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print('incorrect username or password')
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            print('incorrect database name')
        else:
            print(err)

    return cnx


def insert_query_constructor(table, cols):

    col_str = ''
    val_str = ''
    for index, el in enumerate(cols):
        if index == 0:
            col_str = col_str + '(' + el + ', '
            val_str = val_str + '(%s, '
        elif index == len(cols)-1:
            col_str = col_str + el + ')'
            val_str = val_str + '%s)'
        else:
            col_str = col_str + el + ', '
            val_str = val_str + '%s, '

    query = f'INSERT INTO {table} ' + col_str + ' VALUES ' + val_str + ';'
    
    return query



def insert_data(cnx, query, cols, df):

    cursor = cnx.cursor()

    for index, row in df.iterrows():
       
        row_data = [row[col] for col in cols]
        # change pandas nan to none
        row_data = [None if pd.isna(el) else el for el in row_data]

        try:
            cursor.execute(query, row_data)
        except mysql.connector.Error as err:
            print(query)
            print(err)
            

    cnx.commit()
    cursor.close()

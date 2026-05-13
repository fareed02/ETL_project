# Code for ETL operations on Country-GDP data
from io import StringIO
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from icecream import ic
import psycopg2



def save_logs(message):
    with open('./logs/code_log.txt', 'a') as f:
        f.write(f'{datetime.now()}: {message}\n')
        

url = "https://en.wikipedia.org/wiki/List_of_largest_banks"
csv_path = 'input/exchange_rate.csv'


# EXTRACT DATA FROM API
def extract(url):
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    response = requests.get(url, headers=headers, timeout=10)
    tables = pd.read_html(StringIO(response.text))
    df = tables[0]
    save_logs("Data has been extracted")
    return df
df = extract(url)
print(df.head())


# TRANSFORMATION
def transform(df, csv_path):
    exchange_rate = pd.read_csv(csv_path, index_col=0).to_dict()['Rate']
    print(exchange_rate)
    df['assets_usd'] = df['Total assets (December 2025) (US$ billion)']
    df['assets_pkr'] = df['assets_usd'] * exchange_rate['Pkr']
    df['assets_eur'] = df['assets_usd'] * exchange_rate['Eur']
    df['assets_gbp'] = df['assets_usd'] * exchange_rate['GBP']
    df['assets_inr'] = df['assets_usd'] * exchange_rate['Inr']
    print(df.head()) 
    save_logs("Transformation has been completed")

    return df

df = transform(df, csv_path)

print(df.head())

#  LOAD TO DB

def load_to_db(df):

    conn = psycopg2.connect(
        host="localhost",
        database="bank_db",
        user="postgres",
        password="Fareed@20$",
        port="5433"

    )

    cur = conn.cursor()

    for index, row in df.iterrows():

        cur.execute("""
INSERT INTO largest_banks(
bank_name,
total_assets_usd,
assets_usd,
assets_pkr,
assets_inr,
assets_eur,
assets_gbp
)
VALUES (%s,%s,%s,%s,%s,%s,%s)
""", (
    row['Bank name'],
    row['Total assets (December 2025) (US$ billion)'],
    row['assets_usd'],
    row['assets_pkr'],
    row['assets_inr'],
    row['assets_eur'],
    row['assets_gbp']
))

    conn.commit()
    print("Data inserted successfully ✅")
    save_logs('Data saved to DB.')
    cur.close()
    conn.close()

load_to_db(df)


if __name__ == '__main__':
   df = extract(url)
   df = transform(df, csv_path)
   load_to_db(df)


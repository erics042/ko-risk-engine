import requests
import pandas as pd
import os
from ko_test.pfade import CONFIGS, DATA
from dotenv import load_dotenv




def cik_matching_ticker(ticker, json):
    ticker = ticker.upper().replace(".", "-")
    for company in json.values():
        if company["ticker"] == ticker:
            cik = str(company["cik_str"]).zfill(10)
            return cik

def add_cik(headers, ticker_list):
    temp_liste = list()
    ticker_json = requests.get("https://www.sec.gov/files/company_tickers.json",headers=headers).json()
    for ticker in ticker_list:
            cik = cik_matching_ticker(ticker, ticker_json)
            temp_liste.append([ticker, cik])
    return temp_liste

def main():
    load_dotenv()
    headers = {"User-Agent": os.getenv("SEC_USER_AGENT")}
    temp = pd.read_csv(f'{DATA}/ticker_history.csv', usecols=["Ticker"])
    ticker_list = list(temp["Ticker"].unique())
    t_c_list = add_cik(headers, ticker_list)
    df_ticker_list = pd.DataFrame(t_c_list, columns=["ticker", "cik"])
    df_ticker_list.to_csv(f'{DATA}/cik_auto.csv', encoding='utf-8', index=False, header=True)

if __name__ == "__main__":
    main()
    
    
    
    
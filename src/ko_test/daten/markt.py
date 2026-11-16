import yfinance as yf
from ko_test.pfade import DATA
import pandas as pd
import os


def create_files(data_for_files):
    count = 0
    names_for_files=["nasdaq", "vxn", "vix"]
    for entry in data_for_files:
        if not os.path.exists(f"{DATA}/raw/markt/ID{names_for_files[count]}.csv"):
            entry.to_csv(f"{DATA}/raw/markt/ID{names_for_files[count]}.csv", index=False)
        count +=1   

def pruefung(nas_data):
    false_data = list()
    for index, row in nas_data.iterrows():
        date = index
        high = row["High"]
        low = row["Low"]
        close = row["Close"]
        if high == low == close:
            false_data.append([date, high, low, close])
    print(false_data)
    print(len(false_data))

def main():
    nasdaq_ticker = yf.Ticker("^NDX")
    nas_data = nasdaq_ticker.history(period="max", auto_adjust=False)
    vxn_data = pd.read_csv('https://fred.stlouisfed.org/graph/fredgraph.csv?id=VXNCLS')
    vix_data = pd.read_csv('https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS')
    data_for_files=[nas_data, vxn_data, vix_data]
    pruefung(nas_data)
    create_files(data_for_files)
            
if __name__ == "__main__":
    main()
    

    
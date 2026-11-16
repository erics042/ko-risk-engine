import pandas as pd
from ko_test.pfade import DATA, CONFIGS


temp = pd.read_csv(f'{DATA}/stammdaten.csv')
temp.set_index("ticker", inplace=True)
ticker_list = list(temp.index.unique())
x = list()
y = 0

remaining_tickers = ticker_list.copy()

for ticker in ticker_list:
    if ticker not in remaining_tickers:
        continue
    if pd.isna(temp.at[ticker, "nachfolger_ticker"]):
        x.append([ticker, y])
        remaining_tickers.remove(ticker)
        
    else:
        nachfolger_ticker = temp.at[ticker, "nachfolger_ticker"]
        x.append([ticker, y])
        x.append([nachfolger_ticker, y])
        remaining_tickers.remove(ticker)
        if nachfolger_ticker in remaining_tickers:
            remaining_tickers.remove(nachfolger_ticker)
    y += 1



for z in x:
    z.append(z[0].replace(".", "-"))

x_df = pd.DataFrame(x, columns=["ticker", "id", "yh-ticker"])

x_df.to_csv(f"{CONFIGS}/id_aktie.csv", index=False)
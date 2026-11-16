import pandas as pd
from nasdaq_100_ticker_history import tickers_as_of
from ko_test.pfade import DATA, CONFIGS
from dotenv import load_dotenv

def erstellen_dict(daterange, endDate):
    AKT_INDEX= dict()
    old_date = []
    delete_after = []
    abgeschlossen = list()
    day_before = None
    for date in daterange:
        ticker_date = tickers_as_of(date.year, date.month, date.day)
        for ticker in old_date:
            if ticker not in ticker_date and ticker in AKT_INDEX:
                xlist = list((ticker, AKT_INDEX[ticker], day_before.normalize()))
                abgeschlossen.append(xlist)
                AKT_INDEX.pop(ticker)
        for ticker in ticker_date:
            if ticker not in AKT_INDEX:
                AKT_INDEX[ticker] = date.normalize()
        old_date = ticker_date.copy()
        day_before = date
    for ticker in list(AKT_INDEX.keys()):
        ylist = list((ticker, AKT_INDEX[ticker], endDate))
        abgeschlossen.append(ylist)
        AKT_INDEX.pop(ticker)
    return abgeschlossen

def get_mitglieder(datum, abgeschlossen):
    treffer = list()
    date = pd.to_datetime(datum).normalize()
    for x in range(len(abgeschlossen)):
        if date >= abgeschlossen[x][1] and date <= abgeschlossen[x][2]:
            treffer.append(abgeschlossen[x][0])
    return treffer

def main():
    startDate = pd.to_datetime('2015-1-1')
    endDate = pd.to_datetime('2026-1-1')
    daterange = pd.date_range(startDate, endDate).normalize()
    abgeschlossen = erstellen_dict(daterange, endDate)
    df_abgeschlossen = pd.DataFrame(abgeschlossen, columns=["Ticker", "Startdatum", "Enddatum"])
    df_abgeschlossen.to_csv(f'{DATA}/ticker_history.csv', encoding='utf-8', index=False, header=True)
    '''
    test_datum = pd.to_datetime('2022-3-1')
    df_treffer = pd.DataFrame(get_mitglieder(test_datum), columns=["Ticker"])
    df_treffer.to_csv(f'{DATA}/treffer.csv', encoding='utf-8', index=False, header=True)
    '''

if __name__ == "__main__":
    main()
    

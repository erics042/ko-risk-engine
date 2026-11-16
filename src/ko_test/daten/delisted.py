from ko_test.pfade import CONFIGS
from dotenv import load_dotenv
import requests
import os
import pandas as pd

'''
def delisted(API):
    url = f"https://eodhd.com/api/exchange-symbol-list/US?delisted=1&api_token={API}"
    data = requests.get(url)
    data = pd.DataFrame(data)
    list = ["DIRECTV", "Altera", "Staples", "SanDisk", ""]
    data[data["Name"].str.contains("DIRECTV", case=False)]


if __name__ == "__main__":
    load_dotenv()
    API = os.getenv("EODHD_API")
    delisted(API)

'''
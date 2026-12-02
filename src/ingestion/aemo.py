
from datetime import date, timedelta

today = date.today()
end_date = today - timedelta(months=1)
today_year = today.year
today_month = today.month



states = [
    "NSW", "QLD", "SA", "TAS", "VIC"
]

for state in states: 
    
    url = f"https://www.nemweb.com.au/Reports/CURRENT/WebData/NEM/PRICEANDDEMAND/PRICE_AND_DEMAND_199812_{state}1.csv"
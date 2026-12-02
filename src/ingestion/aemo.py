
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

from datetime import date
from dateutil.relativedelta import relativedelta

today = date.today()

start_date = today - relativedelta(years=5)
end_date = today - relativedelta(months=1)

states = ["NSW", "QLD", "SA", "TAS", "VIC"]

current_date = start_date.replace(day=1)
end_date = end_date.replace(day=1)

while current_date <= end_date:
    year = current_date.year
    month = current_date.month

    for state in states:
        url = f"https://www.nemweb.com.au/Reports/CURRENT/WebData/NEM/PRICEANDDEMAND/PRICE_AND_DEMAND__{year}{month:02d}_{state}1.csv"
        

    current_date += relativedelta(months=1)
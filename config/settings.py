AWS_REGION = "ap-southeast-2"
S3_BUCKET = "nem-energy-market-data"
AEMO_URL = "https://www.nemweb.com.au/Reports/CURRENT/WebData/NEM/PRICEANDDEMAND/"
AEMO_STATES = ("NSW", "QLD", "SA", "TAS", "VIC")
AEMO_HISTORY_YEARS = 5
AEMO_S3_PREFIX = "aemo/price_and_demand"


ABS_URL = (
    "https://data.api.abs.gov.au/rest/data/"
    "ABS,ABS_ANNUAL_ERP_ASGS2021/all?lastNObservations=1&format=csvfilewithlabels"
)


STATE_PREFIXES = { 
    "NSW": 1, 
    "VIC": 2, 
    "QLD": 3, 
    "SA": 4, 
    "TAS": 6
}



CAPITAL_CITIES = {
    "NSW": ["Sydney", "Canberra"], 
    "QLD": ["Brisbane"], 
    "SA": ["Adelaide"], 
    "TAS": ["Hobart"], 
    "VIC": ["Melbourne"]
}


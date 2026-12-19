import pandas as pd

from config.settings import (
    ABS_URL,
    AEMO_STATES,
    STATE_PREFIXES, 
    CAPITAL_CITIES
)

class CityListIngestor: 
    def __init__(self): 
        self.abs_url = ABS_URL
        self.state_prefixes = STATE_PREFIXES 
        self.capital_cities = CAPITAL_CITIES
        self.filtered_features = ["REGION_TYPE", "Geography Level", "OBS_VALUE", "Region", "ASGS_2021"]
        
    def retrieve_df(self):
        df = pd.read_csv(self.abs_url)
        return df
    
    def filter_features(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[self.filtered_features].copy()
    
    def filter_by_state(self, state: str, df: pd.DataFrame) -> pd.DataFrame: 
        if state not in self.state_prefixes: 
            raise ValueError(f"Invalid state: {state}. Must be one of {list(self.state_prefixes.keys())}")
        codes = df["ASGS_2021"].astype(str).str[:1]
        prefix = str(self.state_prefixes[state])
        return df.loc[codes.eq(prefix).fillna(False)].copy()
    
    def filter_regions(self, df: pd.DataFrame) -> pd.DataFrame: 
        return df.loc[df["REGION_TYPE"] ==  "SA4"].copy()
        
    def run_data(self, state: str) -> pd.DataFrame: 
        df = self.retrieve_df()
        df_features_reduced = self.filter_features(df)
        df_state = self.filter_by_state(state, df_features_reduced)
        df_regions = self.filter_regions(df_state)
        return df_regions
    
    
df_state = CityListIngestor().run_data("NSW")
print(df_state.head(100))
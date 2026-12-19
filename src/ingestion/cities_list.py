from dotenv import load_dotenv
from google import genai
import pandas as pd
import os

from config.settings import (
    ABS_URL,
    AEMO_STATES,
    STATE_PREFIXES, 
    CAPITAL_CITIES
)


load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

gemini_client = genai.Client(api_key=GOOGLE_API_KEY)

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
    
    def filter_regions(self, df: pd.DataFrame, region_type: str) -> pd.DataFrame: 
        return df.loc[df["REGION_TYPE"] ==  region_type].copy()
    
    def get_capital_city_data(self, df: pd.DataFrame, state: str) -> float:
        if state not in self.capital_cities:
            raise ValueError(f"Invalid state: {state}. Must be one of {list(self.capital_cities)}")

        capital_city = self.capital_cities[state]
        geography_level = df["Geography Level"].astype("string")
        region = df["Region"].astype("string")
        city_rows = (
            geography_level.str.contains("Capital City Statistical Area", case=False, na=False)
            & region.str.contains(
            capital_city, case=False, na=False, regex=False
            )
        )
        values = pd.to_numeric(df.loc[city_rows, "OBS_VALUE"], errors="coerce")
        return float(values.sum(min_count=1))
    
    def get_regional_city_data(
        self,
        sa3_data: pd.DataFrame,
        state: str,
        sa4_data: pd.DataFrame,
    ) -> pd.DataFrame:
        if state not in self.state_prefixes:
            raise ValueError(f"Invalid state: {state}. Must be one of {list(self.state_prefixes)}")
        if state not in self.capital_cities:
            raise ValueError(f"Invalid state: {state}. Must be one of {list(self.capital_cities)}")

        capital_city = self.capital_cities[state]
        sa4_regions = sa4_data["Region"].astype("string")
        capital_sa4 = sa4_regions.str.contains(
            capital_city, case=False, na=False, regex=False
        )
        regional_sa4_codes = (
            sa4_data.loc[~capital_sa4, "ASGS_2021"]
            .astype("string")
            .str.replace(r"\.0$", "", regex=True)
            .dropna()
            .unique()
        )
        sa3_codes = (
            sa3_data["ASGS_2021"]
            .astype("string")
            .str.replace(r"\.0$", "", regex=True)
        )
        regional_sa3 = sa3_data.loc[
            sa3_codes.str.startswith(tuple(regional_sa4_codes), na=False)
        ]
        population_by_region = (
            regional_sa3.assign(
                OBS_VALUE=pd.to_numeric(regional_sa3["OBS_VALUE"], errors="coerce")
            )
            .dropna(subset=["Region"])
            .groupby("Region")["OBS_VALUE"]
            .sum(min_count=1)
        )
        return (
            population_by_region.rename("Population")
            .dropna()
            .rename_axis("Region")
            .reset_index()
        )
        
    def get_coordinates(self, df: pd.DataFrame, state: str) -> pd.DataFrame: 
        new_df = df[["Region", "Population"]].copy() 
        
        prompt = f"""
            Please provide the latitude and longitude for each of the following
            regions in {state}, Australia based on the region names and population data.
            Make the best guess for the coordinates if the region name is not specific enough.
            The output should be in the following format:
            Pandas DataFrame should be returned with the columns: Region, Population,Latitude, Longitude.
        """
        
        response = 
        pass

    def run_data(self, state: str) -> pd.DataFrame:
        df = self.retrieve_df()
        df_features_reduced = self.filter_features(df)
        df_state = self.filter_by_state(state, df_features_reduced)
        sa3_data = self.filter_regions(df_state, "SA3")
        sa4_data = self.filter_regions(df_state, "SA4")
        regional_data = self.get_regional_city_data(sa3_data, state, sa4_data)
        regional_data.insert(1, "Area Type", "Regional SA3")

        capital_city_data = pd.DataFrame(
            [
                {
                    "Region": self.capital_cities[state],
                    "Area Type": "Capital City",
                    "Population": self.get_capital_city_data(df_state, state),
                }
            ]
        )
        
        cities_df = pd.concat([capital_city_data, regional_data], ignore_index=True)
        
        return pd.concat([capital_city_data, regional_data], ignore_index=True)
    
df_nsw = CityListIngestor().run_data("NSW")
print(df_nsw)


df_vic = CityListIngestor().run_data("VIC")
df_qld = CityListIngestor().run_data("QLD")
df_sa = CityListIngestor().run_data("SA")
df_tas = CityListIngestor().run_data("TAS")


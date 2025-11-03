import streamlit as st
from sqlalchemy import create_engine
import pandas as pd

def get_engine():
    
    secrets = st.secrets["connections"]["postgres"]
    
    host = secrets["DB_HOST"]
    port = secrets["DB_PORT"]
    name = secrets["DB_NAME"]
    user = secrets["DB_USER"]
    password = secrets["DB_PASS"]

    
    url = f"postgresql://{user}:{password}@{host}:{port}/{name}"
    engine = create_engine(url)
    return engine

def fetch_df(query: str):
    """Execute SQL query and return a DataFrame."""
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql_query(query, conn)
    return df

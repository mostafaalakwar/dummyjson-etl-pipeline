import pandas as pd
import requests 
import logging

BASE_URL = "https://dummyjson.com"

logger = logging.getLogger(__name__)
# ================================
    # extract data table products 
# ================================
def extract_data(endpoint):
    url = f"{BASE_URL}/{endpoint}"

    logger.info("Starting extraction: %s", endpoint)

    try:
        response = requests.get(url,params={"limit": 0}, timeout=30)
        response.raise_for_status()

        data = response.json()
        data_row=pd.DataFrame(data[endpoint])

        logger.info("Extraction completed successfully: %s",endpoint)
        return data_row

    except requests.exceptions.RequestException:
        logger.exception("Extraction failed: %s",endpoint)
        raise


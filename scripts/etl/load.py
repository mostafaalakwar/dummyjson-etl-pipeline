
from sqlalchemy import create_engine
import urllib
import logging
import os
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

params = urllib.parse.quote_plus(
    f"Driver={{{os.getenv('DB_DRIVER')}}};"
    f"Server={os.getenv('DB_SERVER')};"
    f"Database={os.getenv('DB_NAME')};"
    f"Trusted_Connection={os.getenv('DB_TRUSTED_CONNECTION')};"
    f"TrustServerCertificate={os.getenv('DB_TRUST_SERVER_CERTIFICATE')};"
)

engine= create_engine(f'mssql+pyodbc:///?odbc_connect={params}')


def load_sql_server(df,table_name):

    try:
        logger.info("Starting loading table: %s | Rows: %d", table_name, len(df))
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists='replace',
            index=False
        )
        logger.info("Successfully loaded table: %s | Rows: %d", table_name, len(df))
   
    except Exception:
        logger.exception("Failed to load table: %s", table_name)
        raise
    




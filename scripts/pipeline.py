from etl.extract import extract_data
from etl.transform import transform_product,transform_orders,transform_customers,transform_order_items
from etl.load import load_sql_server
import logging
from pathlib import Path




PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(
            LOG_DIR/"pipeline.log",
            encoding="utf-8"
        )
    ]
)

logger = logging.getLogger(__name__)



def run_pipline ():
    logger.info("starting pipline")

    product_df=extract_data("products")
    customers_df=extract_data("users")
    orders_df=extract_data("carts")

    logger.info("extract data from API successful")

    logger.info("starting transformation data")

    product=transform_product(product_df)
    customers=transform_customers(customers_df)
    orders=transform_orders(orders_df)
    order_items=transform_order_items(orders_df)


    logger.info("transformation data successful ")

    logger.info("starting loading data")



    load_sql_server(product,'product_dim')
    load_sql_server(customers,'customers_dim')
    load_sql_server(orders,'orders_fact')
    load_sql_server(order_items,'order_items_fact')


    logger.info("load data successful")



    logger.info("ETL pipline completed")



if __name__ == "__main__":
    run_pipline()




import pandas as pd
import logging



logger = logging.getLogger(__name__)

def transform_product(products_df):
    try:
        products_df_new=products_df.copy()
        products_df_new ['width']=products_df_new['dimensions'].apply(lambda x: x.get('width')if isinstance(x, dict) else None)
        products_df_new['height']=products_df_new['dimensions'].apply(lambda x:x.get('height')if isinstance(x, dict) else None)
        products_df_new['depth']=products_df_new['dimensions'].apply(lambda x:x.get('depth')if isinstance(x, dict) else None)
        products_df_new["brand"] = ( products_df_new["brand"].replace(r"^\s*$", pd.NA, regex=True).fillna("Unknown"))
        products_df_new=products_df_new[[    
            "id" ,  "title" ,"category" ,"price" , "discountPercentage" ,"rating" , "stock" ,"brand" ,"sku" ,"weight","width","height","depth",
            "warrantyInformation" ,  "shippingInformation",    "availabilityStatus" ,"returnPolicy" 
        ]]

        products_df_new=products_df_new.rename(columns={
            "id" : "product_id",
            "title" : "product_name",
            "category" : "category",
            "price" : "price",
            "discountPercentage" : "discount_percentage",
            "rating" : "rating",
            "stock" : "stock",
            "brand" : "brand",
            "sku" : "sku",
            "weight":"weight",
            "width" : "width",
            "height" : "height",
            "depth" : "depth",
            "warrantyInformation" : "warranty_information",
            "shippingInformation" : "shipping_information",
            "availabilityStatus" : "availability_status",
            "returnPolicy" : "return_policy"

        })
        # ++++++++++++++
        # Validation the data 
        # ++++++++++++++
        if (products_df_new['price'] < 0).any():
            raise ValueError("Product price cannot be negative")

        if not products_df_new['discount_percentage'].between(0, 100).all():
            raise ValueError("Product discount percentage must be between 0 and 100")

        if not products_df_new['rating'].between(0, 5).all():
            raise ValueError("Product rating must be between 0 and 5")

        if (products_df_new['stock'] < 0).any():
            raise ValueError("Product stock cannot be negative")

        if products_df_new['product_id'].duplicated().any():
            raise ValueError("Duplicate product_id found")

        if products_df_new['product_id'].isna().any():
            raise ValueError("Missing product_id found")

        if products_df_new['product_name'].isna().any():
            raise ValueError("Missing product_name found")

        if products_df_new['product_name'].str.strip().eq('').any():
            raise ValueError("Empty product_name found")


        
        logger.info("transformation data successful: products ")
        return products_df_new 
    
    except Exception:
        logger.exception("transformation data failed: products ")
        raise




def transform_orders(carts_df):
    try:
        order_fact=carts_df.copy()
        order_fact['discounted_amount']=order_fact['total']-order_fact['discountedTotal']
        # order_fact['discount_percentage']=(order_fact['discounted_amount']/order_fact['total'] )*100
        order_fact['discount_percentage'] = (order_fact['discounted_amount']/(order_fact['total'].where(order_fact['total'] != 0))*(100))
        
        order_fact=order_fact[[
            'id','userId','totalProducts','totalQuantity','total','discountedTotal','discounted_amount','discount_percentage'
        ]]

        order_fact=order_fact.rename(columns={

        'id':'order_id',
        'userId':'customer_id' ,
        'totalProducts':'total_products',
        'totalQuantity':'total_quantity',
        'total':'price_total',
        'discountedTotal':'discounted_total'

        })

        if order_fact['order_id'].duplicated().any():
            raise ValueError("Duplicate order_id found")
        if order_fact['order_id'].isna().any():
            raise ValueError("Missing order_id found")
        if order_fact['customer_id'].isna().any():
            raise ValueError("Missing customer_id found in orders")    
        if (order_fact['price_total'] < 0).any():
            raise ValueError("Order total cannot be negative") 
        if (order_fact['discounted_total'] > order_fact['price_total']).any():
            raise ValueError("Discounted total cannot exceed order total")
        if (order_fact['discounted_amount'] < 0).any():
            raise ValueError("Discounted amount cannot be negative")
        valid_discount = order_fact['discount_percentage'].dropna()

        if not valid_discount.between(0, 100).all():
            raise ValueError("Order discount percentage must be between 0 and 100")
        

        
        logger.info("transformation data successful: orders ")
        return order_fact
        
    except Exception:
        logger.exception("transformation data failed: orders ")
        raise
 

def transform_order_items(carts_df):
    try:
        order_item_fact=carts_df.copy()

        order_item_fact=order_item_fact.explode('products') 


        order_item_fact["order_item_number"] = (
            order_item_fact.groupby("id").cumcount() + 1
        )

        order_item_fact['product_id']=order_item_fact['products'].apply(lambda x:x.get('id')if isinstance(x,dict)else None)
        order_item_fact['unit_price']=order_item_fact['products'].apply(lambda x:x.get('price')if isinstance(x,dict)else None)
        order_item_fact['quantity']=order_item_fact['products'].apply(lambda x:x.get('quantity')if isinstance(x,dict)else None)
        order_item_fact['total_price']=order_item_fact['products'].apply(lambda x:x.get('total')if isinstance(x,dict)else None)
        order_item_fact['discounted_Total']=order_item_fact['products'].apply(lambda x:x.get('discountedTotal')if isinstance(x,dict)else None)
        order_item_fact['discounted_amount']=order_item_fact['total_price']-order_item_fact['discounted_Total']
        order_item_fact['discount_percentage']=order_item_fact['products'].apply(lambda x:x.get('discountPercentage')if isinstance(x,dict)else None)



        order_item_fact=order_item_fact[[
            'id','order_item_number','product_id','unit_price','quantity','total_price','discounted_Total', 'discounted_amount','discount_percentage'
        ]]

        order_item_fact=order_item_fact.rename(columns={

            'id':'order_id',
            'discounted_Total':'discounted_total'
        })

        if order_item_fact['product_id'].isna().any():
           raise ValueError("Missing product_id found in order items")
        if order_item_fact.duplicated(subset=['order_id', 'order_item_number']).any():
            raise ValueError("Duplicate order item found")
        if (order_item_fact['quantity'] <= 0).any():
            raise ValueError("Order item quantity must be greater than zero")
        if (order_item_fact['unit_price'] < 0).any():
            raise ValueError("Order item unit price cannot be negative")
        
        expected_total = (order_item_fact['unit_price']* order_item_fact['quantity'])
        if not expected_total.equals(order_item_fact['total_price']):
            raise ValueError("Order item total price calculation is incorrect")
        if (order_item_fact['discounted_amount'] < 0).any():
            raise ValueError("Order item discounted amount cannot be negative")



        logger.info("transformation data successful: order_item ")
        return order_item_fact
        
    except Exception:
        logger.exception("transformation data failed: order_item ")
        raise




def transform_customers(users_df):
    try:
        customer_df=users_df.copy()
        customer_df['country']=customer_df['address'].apply(lambda x:x.get('country')if isinstance(x, dict) else None) 
        customer_df['state']=customer_df['address'].apply(lambda x:x.get('state')if isinstance(x, dict) else None)
        customer_df['city']=customer_df['address'].apply(lambda x:x.get('city')if isinstance(x, dict) else None)
        customer_df['postalCode']=customer_df['address'].apply(lambda x:x.get('postalCode')if isinstance(x, dict) else None)
        customer_df['street']=customer_df['address'].apply(lambda x:x.get('address')if isinstance(x, dict) else None)

        customer_df['birthDate']=pd.to_datetime(customer_df['birthDate'],errors='coerce')

        customer_df['maidenName'] = customer_df['maidenName'].replace(r'^\s*$', None, regex=True).fillna("Unknown")


        customer_df=customer_df[[ 
            'id','firstName','lastName','maidenName','age','gender','email','phone','birthDate','country','state','city','street','postalCode'
        ]]

        customer_df=customer_df.rename(columns={
            'id':'customer_id',
            'firstName':'first_name',
            'lastName':'last_name',
            'maidenName':'maiden_name',
            'age':'age',
            'gender':'gender',
            'email':'email',
            'phone':'phone',
            'birthDate':'birth_date',
            'country':'country',
            'state':'state',
            'city':'city',
            'street':'street',
            'postalCode':'zip_code'

        })

        if customer_df['customer_id'].duplicated().any():
            raise ValueError("Duplicate customer_id found")

        if customer_df['customer_id'].isna().any():
            raise ValueError("Missing customer_id found")

        if customer_df['email'].isna().any():
            raise ValueError("Missing customer email found")

        if customer_df['email'].str.strip().eq('').any():
            raise ValueError("Empty customer email found")

        if (customer_df['age'] < 0).any():
            raise ValueError("Customer age cannot be negative")
        if customer_df['age'].isna().any():
            raise ValueError("Missing customer age found")



        logger.info("transformation data successful: customers ")
        return customer_df
        
    except Exception:
        logger.exception("transformation data failed: customers  ")
        raise




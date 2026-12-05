import pandas as pd
from sqlalchemy import create_engine, text
import time

# DB_URI = "postgresql://POSTGRES_USER:POSTGRES_PASSWORD@localhost:5432/POSTGRES_DB"
DB_URI = "postgresql://dataco_admin:dataco_pass_2026@localhost:5433/dataco_dw"
FILE_PATH = "data/DataCoSupplyChainDataset.csv"

def load_star_schema():
    start_time = time.time()
    engine = create_engine(DB_URI)

    df = pd.read_csv(FILE_PATH, encoding='latin-1')

    #Limpieza de fechas y valores nulos críticos
    df['order_date'] = pd.to_datetime(df['order date (DateOrders)'])
    df['shipping_date'] = pd.to_datetime(df['shipping date (DateOrders)'])
    df['Customer Lname'] = df['Customer Lname'].fillna('Unknown')
    df['Order City'] = df['Order City'].fillna('Unknown')
    df['Order State'] = df['Order State'].fillna('Unknown')

    #Limpiar tablas antes de cargar para permitir re-ejecuciones limpias
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE fact_orders, dim_customers, dim_products, dim_geography, dim_shipping RESTART IDENTITY CASCADE;"))

    # ---------------------------------------------------------
    # 2. CARGAR DIMENSIONES
    # ---------------------------------------------------------
    dim_customers = df[[
        'Customer Id', 'Customer Fname', 'Customer Lname', 'Customer Segment', 'Customer Country', 'Customer City', 'Customer State'
        ]].drop_duplicates(subset=['Customer Id']).copy()

    dim_customers.columns = [
        'customer_id', 'first_name', 'last_name', 'segment', 'customer_country', 'customer_city', 'customer_state'
    ]

    dim_customers.to_sql('dim_customers', engine, if_exists='append', index=False, chunksize=5000)

    #dim_products
    dim_products = df[[
        'Product Card Id', 'Product Name', 'Category Id', 'Category Name', 'Department Id', 'Department Name', 'Product Price'
    ]].drop_duplicates(subset=['Product Card Id']).copy()

    dim_products.columns = [
        'product_card_id', 'product_name', 'category_id', 'category_name', 'department_id', 'department_name', 'product_price'
    ]

    dim_products.to_sql('dim_products', engine, if_exists='append', index=False, chunksize=5000)

    # dim_geography
    dim_geo = df[['Market', 'Order Region', 'Order Country', 'Order State', 'Order City']].drop_duplicates().copy()
    dim_geo.columns = ['market', 'order_region', 'order_country', 'order_state', 'order_city']
    dim_geo.to_sql('dim_geography', engine, if_exists='append', index=False, chunksize=5000)

    # dim_shipping
    dim_ship = df[['Shipping Mode', 'Delivery Status']].drop_duplicates().copy()
    dim_ship.columns = ['shipping_mode', 'delivery_status']
    dim_ship.to_sql('dim_shipping', engine, if_exists='append', index=False)

    # ---------------------------------------------------------
    # 3. RECUPERAR LLAVES SUBROGADAS Y CARGAR FACT_ORDERS
    # ---------------------------------------------------------

    geo_db = pd.read_sql("SELECT * FROM dim_geography", engine)
    ship_db = pd.read_sql("SELECT * FROM dim_shipping", engine)

    # Cruzar DataFrame principal con las dimensiones para obtener sus IDs
    df_merged = df.merge(
        geo_db,
        left_on=['Market', 'Order Region', 'Order Country', 'Order State', 'Order City'],
        right_on=['market', 'order_region', 'order_country', 'order_state', 'order_city'],
        how='left'
    ).merge(
        ship_db,
        left_on=['Shipping Mode', 'Delivery Status'],
        right_on=['shipping_mode', 'delivery_status'],
        how='left'
    )

    fact_orders = df_merged[[
        'Order Item Id', 'Order Id', 'Customer Id', 'Product Card Id',
        'geography_key', 'shipping_key', 'order_date', 'shipping_date',
        'Order Status', 'Days for shipping (real)', 'Days for shipment (scheduled)',
        'Late_delivery_risk', 'Order Item Quantity', 'Sales',
        'Order Item Discount', 'Order Profit Per Order'
    ]].copy()

    fact_orders.columns = [
        'order_item_id', 'order_id', 'customer_id', 'product_card_id',
        'geography_key', 'shipping_key', 'order_date', 'shipping_date',
        'order_status', 'days_for_shipping_real', 'days_for_shipment_scheduled',
        'late_delivery_risk', 'quantity', 'sales',
        'discount_amount', 'profit_per_order'
    ]

    fact_orders.to_sql('fact_orders', engine, if_exists='append', index=False, chunksize=10000, method='multi')

    #Actualizar estadísticas de PostgreSQL para el optimizador de consultas
    with engine.begin() as conn:
        conn.execute(text("ANALYZE;"))

        elapsed = time.time() - start_time
        print(f"\n Carga completada en {elapsed:.2f} segundos. Total de filas cargadas en fact_orders: {fact_orders.shape[0]:,}")

if __name__ == "__main__":
    load_star_schema()
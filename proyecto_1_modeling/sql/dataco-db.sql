-- Limpieza previa por si necesitas re-ejecutar
DROP TABLE IF EXISTS fact_orders CASCADE;
DROP TABLE IF EXISTS dim_customers CASCADE;
DROP TABLE IF EXISTS dim_products CASCADE;
DROP TABLE IF EXISTS dim_geography CASCADE;
DROP TABLE IF EXISTS dim_shipping CASCADE;

-- 1. DIMENSIÓN CLIENTES
CREATE TABLE dim_customers (
    customer_id INT PRIMARY KEY,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    segment VARCHAR(50),
    customer_country VARCHAR(100),
    customer_city VARCHAR(100),
    customer_state VARCHAR(100)
);

-- 2. DIMENSIÓN PRODUCTOS
CREATE TABLE dim_products (
    product_card_id INT PRIMARY KEY,
    product_name VARCHAR(255),
    category_id INT,
    category_name VARCHAR(100),
    department_id INT,
    department_name VARCHAR(100),
    product_price NUMERIC(10, 2)
);

-- 3. DIMENSIÓN GEOGRAFÍA (Destino de la orden)
CREATE TABLE dim_geography (
    geography_key SERIAL PRIMARY KEY,
    market VARCHAR(50),
    order_region VARCHAR(100),
    order_country VARCHAR(100),
    order_state VARCHAR(100),
    order_city VARCHAR(100),
    UNIQUE (market, order_region, order_country, order_state, order_city)
);

-- 4. DIMENSIÓN ENVÍOS
CREATE TABLE dim_shipping (
    shipping_key SERIAL PRIMARY KEY,
    shipping_mode VARCHAR(50),
    delivery_status VARCHAR(50),
    UNIQUE (shipping_mode, delivery_status)
);

-- 5. TABLA DE HECHOS (Grano: Order Item Id)
CREATE TABLE fact_orders (
    order_item_id INT PRIMARY KEY,
    order_id INT NOT NULL,
    customer_id INT NOT NULL REFERENCES dim_customers(customer_id),
    product_card_id INT NOT NULL REFERENCES dim_products(product_card_id),
    geography_key INT NOT NULL REFERENCES dim_geography(geography_key),
    shipping_key INT NOT NULL REFERENCES dim_shipping(shipping_key),
    order_date TIMESTAMP NOT NULL,
    shipping_date TIMESTAMP,
    order_status VARCHAR(50) NOT NULL,
    days_for_shipping_real INT,
    days_for_shipment_scheduled INT,
    late_delivery_risk INT,
    quantity INT,
    sales NUMERIC(12, 2),
    discount_amount NUMERIC(12, 2),
    profit_per_order NUMERIC(12, 2)
);

-- ÍNDICES PARA ACELERAR CONSULTAS ANALÍTICAS (OLAP)
CREATE INDEX idx_fact_customer ON fact_orders(customer_id);
CREATE INDEX idx_fact_product ON fact_orders(product_card_id);
CREATE INDEX idx_fact_geography ON fact_orders(geography_key);
CREATE INDEX idx_fact_shipping ON fact_orders(shipping_key);
CREATE INDEX idx_fact_order_date ON fact_orders(order_date);
CREATE INDEX idx_fact_status ON fact_orders(order_status);
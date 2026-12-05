-- =========================================================================
-- KPI 1: Top 5 Regiones con mayor tasa de retraso e impacto financiero
-- =========================================================================
SELECT
    g.market,
    g.order_region,
    COUNT(f.order_item_id) AS total_envios,
    SUM(f.late_delivery_risk) AS envios_retrasados,
    ROUND(AVG(f.late_delivery_risk) * 100, 2) AS pct_retraso,
    ROUND(SUM(f.sales), 2) AS ventas_totales_usd
FROM fact_orders f
JOIN dim_geography g ON f.geography_key = g.geography_key
GROUP BY g.market, g.order_region
HAVING COUNT(f.order_item_id) > 1000
ORDER BY pct_retraso DESC
LIMIT 5;

-- =========================================================================
-- KPI 2: Cuantificación exacta de pérdidas por Fraude (SUSPECTED_FRAUD)
-- =========================================================================
SELECT
    g.market,
    s.shipping_mode,
    COUNT(DISTINCT f.order_id) AS ordenes_fraudulentas,
    ROUND(SUM(f.sales), 2) AS monto_riesgo_usd,
    ROUND(SUM(f.profit_per_order), 2) AS impacto_ganancia_usd
FROM fact_orders f
JOIN dim_geography g ON f.geography_key = g.geography_key
JOIN dim_shipping s ON f.shipping_key = s.shipping_key
WHERE f.order_status = 'SUSPECTED_FRAUD'
GROUP BY g.market, s.shipping_mode
ORDER BY monto_riesgo_usd DESC
LIMIT 10;


-- =========================================================================
-- KPI 3: Crecimiento Mensual (MoM) y Ranking de Categorías (Window Functions)
-- =========================================================================
WITH monthly_sales AS (
    SELECT 
        DATE_TRUNC('month', f.order_date)::DATE AS mes,
        p.category_name,
        ROUND(SUM(f.sales), 2) AS ventas_mes
    FROM fact_orders f
    JOIN dim_products p ON f.product_card_id = p.product_card_id
    WHERE f.order_status NOT IN ('CANCELED', 'SUSPECTED_FRAUD')
    GROUP BY 1, 2
)
SELECT 
    mes,
    category_name,
    ventas_mes,
    RANK() OVER (PARTITION BY mes ORDER BY ventas_mes DESC) AS ranking_mes,
    LAG(ventas_mes) OVER (PARTITION BY category_name ORDER BY mes) AS ventas_mes_anterior,
    ROUND(
        ((ventas_mes - LAG(ventas_mes) OVER (PARTITION BY category_name ORDER BY mes)) / 
        NULLIF(LAG(ventas_mes) OVER (PARTITION BY category_name ORDER BY mes), 0)) * 100, 
    2) AS crecimiento_mom_pct
FROM monthly_sales
WHERE mes >= '2017-01-01'
ORDER BY mes DESC, ranking_mes ASC
LIMIT 15;

-- =========================================================================
-- KPI 4: Auditoría de Rendimiento con EXPLAIN ANALYZE
-- =========================================================================
EXPLAIN ANALYZE
SELECT 
    order_id, order_date, order_status, sales, profit_per_order
FROM fact_orders
WHERE order_status = 'SUSPECTED_FRAUD'
  AND order_date >= '2017-01-01';
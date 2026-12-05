import pandas as pd
import os

FILE_PATH = "data/DataCoSupplyChainDataset.csv"

def run_data_audit():

    # Revisar si el archivo existe
    if not os.path.exists(FILE_PATH):
        print(f"File not found: {FILE_PATH}")
        return

    # Read the dataset
    df = pd.read_csv(FILE_PATH, encoding='latin-1', )

    # Display basic information about the dataset
    print("\n" + "="*50)
    print("1. Dataset Summary:")
    print("="*50)
    print(f"Filas totales: {df.shape[0]:,}")
    print(f"Columnas totales: {df.shape[1]:,}")

    # Auditoría de valores nulos
    print("\n" + "="*50)
    print("2. Auditoría de valores nulos:")
    print("="*50)
    # Se calcula la cantidad de valores nulos por columna y se muestran las 10 columnas con más valores nulos
    nulls = df.isnull().sum()
    print(nulls[nulls > 0].sort_values(ascending=False).head(10))

    # Verificación de duplicados
    print("\n" + "="*50)
    print("3. Verificación de duplicados:")
    print("="*50)
    print(f"Filas duplicadas: {df.duplicated().sum()}")
    print(f"Order ID únicos: {df['Order Id'].nunique():,}")
    print(f"Order Item ID únicos: {df['Order Item Id'].nunique():,}")
    print(f"Customer ID únicos: {df['Customer Id'].nunique():,}")

    # Métricas de negocio reales
    print("\n" + "="*50)
    print("4. Métricas de negocio reales:")
    print("="*50)
    # Calcular el porcentaje de envíos con riesgo o retraso
    late_rate = df['Late_delivery_risk'].mean() * 100
    print(f"Porcentaje de envíos con riesgo o retraso: {late_rate:.2f}%") # en la columna 'Late_delivery_risk', 1 indica riesgo de retraso y 0 indica que no hay riesgo
    print("\n Distribución de estatus de órdenes: ")
    print(df['Order Status'].value_counts()) # conteo de estatus de órdenes
    print("\n")
    print(df['Order Status'].value_counts(normalize=True) * 100) # % que representa cada estatus de órdenes

if __name__ == "__main__":
    run_data_audit()
import os
import json
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any

def calcular_energia_autoconsumida(directorio: str, mes_inicio: int, anio_inicio: int, mes_fin: int, anio_fin: int) -> Dict[str, Any]:
    """
    Calcula la energía de autoconsumo por usuario y mes dentro del rango especificado.

    Args:
        directorio (str): Directorio donde están los archivos JSON de datos energéticos.
        mes_inicio (int): Mes de inicio (1-12).
        anio_inicio (int): Año de inicio.
        mes_fin (int): Mes de fin (1-12).
        anio_fin (int): Año de fin.

    Returns:
        Dict con el resultado del cálculo, incluyendo DataFrame en formato JSON serializable.
    """
    # Validar rango de fechas
    fecha_inicio = datetime(anio_inicio, mes_inicio, 1)
    if mes_fin == 12:
        fecha_fin = datetime(anio_fin + 1, 1, 1)
    else:
        fecha_fin = datetime(anio_fin, mes_fin + 1, 1)

    # Lista para almacenar todos los datos
    all_data = []

    # Leer todos los archivos JSON en el directorio
    for filename in os.listdir(directorio):
        if filename.endswith('.json') and not filename.startswith('__'):
            filepath = os.path.join(directorio, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    all_data.extend(data)
            except Exception as e:
                print(f"Error leyendo {filename}: {e}")
                continue

    if not all_data:
        return {
            "status": "error",
            "message": "No se encontraron datos válidos en el directorio"
        }

    # Convertir a DataFrame
    df = pd.DataFrame(all_data)

    # Convertir date a datetime
    df['date'] = pd.to_datetime(df['date'], format='%Y/%m/%d')

    # Filtrar por rango de fechas
    df_filtered = df[(df['date'] >= fecha_inicio) & (df['date'] < fecha_fin)].copy()

    if df_filtered.empty:
        return {
            "status": "error",
            "message": "No hay datos en el rango de fechas especificado"
        }

    # Rellenar NaN con 0 para sumas
    df_filtered[['consumptionKWh', 'surplusEnergyKWh', 'generationEnergyKWh', 'selfConsumptionEnergyKWh']] = \
        df_filtered[['consumptionKWh', 'surplusEnergyKWh', 'generationEnergyKWh', 'selfConsumptionEnergyKWh']].fillna(0)

    # Crear columna de mes-año para agrupar
    df_filtered['mes_anio'] = df_filtered['date'].dt.to_period('M')

    # Agrupar por cups y mes_anio, sumar los valores
    grouped = df_filtered.groupby(['cups', 'mes_anio']).agg({
        'consumptionKWh': 'sum',
        'surplusEnergyKWh': 'sum',
        'generationEnergyKWh': 'sum',
        'selfConsumptionEnergyKWh': 'sum'
    }).reset_index()

    # Pivotear para tener meses como columnas
    pivot = grouped.pivot(index='cups', columns='mes_anio', values=['consumptionKWh', 'surplusEnergyKWh', 'generationEnergyKWh', 'selfConsumptionEnergyKWh'])

    # Renombrar columnas para el formato deseado: mes_con, mes_sur, etc.
    new_columns = []
    for col in pivot.columns:
        mes = str(col[1])  # e.g., '2025-01'
        tipo = col[0]
        if tipo == 'consumptionKWh':
            abreviado = 'con'
        elif tipo == 'surplusEnergyKWh':
            abreviado = 'sur'
        elif tipo == 'generationEnergyKWh':
            abreviado = 'gen'
        elif tipo == 'selfConsumptionEnergyKWh':
            abreviado = 'self'
        new_columns.append(f"{mes}_{abreviado}")
    pivot.columns = new_columns

    # Calcular totales
    total_con = pivot.filter(regex='_con$').sum(axis=1)
    total_sur = pivot.filter(regex='_sur$').sum(axis=1)
    total_gen = pivot.filter(regex='_gen$').sum(axis=1)
    total_self = pivot.filter(regex='_self$').sum(axis=1)

    # Crear DataFrame de totales
    totales_df = pd.DataFrame({
        'total_con': total_con,
        'total_sur': total_sur,
        'total_gen': total_gen,
        'total_self': total_self
    })

    # Combinar
    result_df = pd.concat([pivot, totales_df], axis=1)

    # Reordenar columnas: para cada mes, con, sur, gen, self, luego totales
    meses = sorted(set([col.split('_')[0] for col in pivot.columns if '_' in col]))
    ordered_columns = []
    for mes in meses:
        for cat in ['con', 'sur', 'gen', 'self']:
            col_name = f"{mes}_{cat}"
            if col_name in result_df.columns:
                ordered_columns.append(col_name)
    # Agregar totales al final
    ordered_columns.extend(['total_con', 'total_sur', 'total_gen', 'total_self'])
    result_df = result_df[ordered_columns]

    # Generar archivo CSV
    output_filename = f"energia_autoconsumida_{anio_inicio}_{mes_inicio:02d}_{anio_fin}_{mes_fin:02d}.csv"
    output_path = os.path.join(directorio, output_filename)
    result_df.to_csv(output_path, index=True)  # index=True para incluir cups como índice, pero mejor resetear

    # Resetear índice para incluir cups como columna
    result_df_reset = result_df.reset_index()
    result_df_reset.to_csv(output_path, index=False)

    return {
        "status": "ok",
        "directorio": directorio,
        "rango_fechas": {
            "inicio": f"{anio_inicio}-{mes_inicio:02d}",
            "fin": f"{anio_fin}-{mes_fin:02d}"
        },
        "usuarios_procesados": len(result_df),
        "output_file": output_path
    }
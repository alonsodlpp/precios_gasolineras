import pandas as pd

def procesar_gasolineras(datos):
    df = pd.DataFrame(datos)

    columnas_precios = [
        col for col in df.columns
        if col.startswith("Precio ")
    ]

    for columna in columnas_precios:
        df[columna] = pd.to_numeric(
            df[columna]
            .astype(str)
            .str.strip()
            .str.replace(",", ".", regex=False),
            errors="coerce"
        )

    for columna in ["Latitud", "Longitud (WGS84)"]:
        if columna in df.columns:
            df[columna] = pd.to_numeric(
                df[columna]
                .astype(str)
                .str.replace(",", ".", regex=False),
                errors="coerce"
            )
            
    df.loc[df['Rótulo'].str.contains('REPSOL', na=False), 'Rótulo'] = 'REPSOL'
    df.loc[df['Rótulo'].str.contains('MOEVE', na=False), 'Rótulo'] = 'MOEVE'
    df.loc[df['Rótulo'].str.contains('CEPSA', na=False), 'Rótulo'] = 'MOEVE'

    return df


def filtrar_gasolineras(
    df,
    combustible,
    municipios=None,
    marcas=None
):
    df = df.dropna(subset=[combustible]).copy()

    if municipios:
        df = df[df["Municipio"].isin(municipios)]

    if marcas:
        df = df[df["Rótulo"].isin(marcas)]

    return df.sort_values(
        by=combustible,
        ascending=True
    )

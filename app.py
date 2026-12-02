import streamlit as st
import pandas as pd

from api import obtener_gasolineras, PROVINCIAS

from procesamiento import (
    procesar_gasolineras,
    filtrar_gasolineras
)


# CONFIGURACIÓN

st.set_page_config(
    page_title="Mi Gasolinera",
    page_icon="⛽",
    layout="wide"
)


# CACHÉ DE LA API: 30 MINUTOS

@st.cache_data(ttl=1800)
def cargar_datos(id_provincia):

    datos = obtener_gasolineras(id_provincia)

    return procesar_gasolineras(datos)


# COMBUSTIBLES DISPONIBLES

COMBUSTIBLES = {
    "Gasolina 95": "Precio Gasolina 95 E5",
    "Gasolina 98": "Precio Gasolina 98 E5",
    "Diésel normal": "Precio Gasoleo A",
    "Diésel premium": "Precio Gasoleo Premium",
    "GLP": "Precio Gases licuados del petróleo",
    "AdBlue": "Precio Adblue"
}


# CABECERA

st.title("⛽ Mi Gasolinera")

st.caption(
    "Comparador de precios de carburantes en España"
)


# FILTROS LATERALES

st.sidebar.header("Filtros")


# SELECCIONAR PROVINCIA

provincia = st.sidebar.selectbox(
    "Provincia",
    options=list(PROVINCIAS.keys()),
    index=list(PROVINCIAS.keys()).index("Salamanca")
)


# SELECCIONAR COMBUSTIBLE

combustible_nombre = st.sidebar.selectbox(
    "Combustible",
    options=list(COMBUSTIBLES.keys())
)

combustible = COMBUSTIBLES[combustible_nombre]


# CARGAR DATOS

try:

    with st.spinner(
        "Consultando datos del Ministerio..."
    ):

        df = cargar_datos(
            PROVINCIAS[provincia]
        )


    st.sidebar.success(
        f"{len(df)} gasolineras encontradas"
    )


    # FILTRO DE MUNICIPIOS

    municipios = sorted(
        df["Municipio"]
        .dropna()
        .unique()
        .tolist()
    )
    # if provincia=="Álava":
    #     municipio_por_defecto = "Vitoria"
    # elif provincia=="Vizcaya":
    #     municipio_por_defecto = "Bilbao"
    # elif provincia=="Guipúzcoa":
    #     municipio_por_defecto = "San Sebastián"
    # else:
    #     municipio_por_defecto = provincia

    if provincia in ["Álava", "Vizcaya", "Guipúzcoa"]:
        municipio_por_defecto=None
    else:
        municipio_por_defecto=provincia

    municipios_seleccionados = st.sidebar.multiselect(
        "Municipios",
        options=municipios,
        placeholder="Todos los municipios",
        help=(
            "Puedes seleccionar varios municipios. "
            "Si no seleccionas ninguno, aparecerán todos."
        ),
        default=[municipio_por_defecto]
    )


    # FILTRO DE MARCAS

    marcas = sorted(
        df["Rótulo"]
        .dropna()
        .unique()
        .tolist()
    )

    marcas_seleccionadas = st.sidebar.multiselect(
        "Marcas de gasolineras",
        options=marcas,
        default=[],
        placeholder="Todas las marcas",
        help=(
            "Puedes seleccionar varias marcas. "
            "Si no seleccionas ninguna, aparecerán todas."
        )
    )


    # APLICAR FILTROS

    resultados = filtrar_gasolineras(
        df,
        combustible,
        municipios_seleccionados,
        marcas_seleccionadas
    )


    # RESULTADOS

    st.subheader(
        f"Resultados: {combustible_nombre}"
    )


    if resultados.empty:

        st.warning(
            "No hay precios disponibles para estos filtros."
        )

    else:

        # INDICADORES

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Gasolineras",
            len(resultados)
        )

        col2.metric(
            "Precio mínimo",
            f"{resultados[combustible].min():.3f} €/L"
        )

        col3.metric(
            "Precio medio",
            f"{resultados[combustible].mean():.3f} €/L"
        )


        # TABLA DE RESULTADOS

        columnas = list(dict.fromkeys([

            "Rótulo",

            "Dirección",

            "Municipio",

            combustible,

            "Precio Gasoleo A",

            "Precio Gasoleo Premium",

            "Precio Gasolina 95 E5"

        ]))


        columnas = [
            c for c in columnas
            if c in resultados.columns
        ]


        st.dataframe(
            resultados[columnas],
            hide_index=True,
            use_container_width=True
        )


        # DESCARGAR CSV

        csv = resultados.to_csv(
            index=False,
            sep=";",
            decimal=","
        ).encode("utf-8-sig")


        st.download_button(
            "📥 Descargar resultados CSV",
            data=csv,
            file_name="gasolineras.csv",
            mime="text/csv"
        )


        # MAPA

        st.subheader(
            "Mapa de gasolineras"
        )

        columnas_coordenadas = [
            "Latitud",
            "Longitud (WGS84)"
        ]


        if all(
            c in resultados.columns
            for c in columnas_coordenadas
        ):

            mapa = resultados[
                columnas_coordenadas
            ].dropna().rename(

                columns={
                    "Latitud": "lat",
                    "Longitud (WGS84)": "lon"
                }

            )


            if not mapa.empty:

                st.map(mapa)

            else:

                st.info(
                    "No hay coordenadas disponibles "
                    "para mostrar el mapa."
                )

        else:

            st.info(
                "La API no ha devuelto las coordenadas "
                "necesarias para el mapa."
            )


except Exception as e:

    st.error(
        f"Error al consultar los datos: {e}"
    )


import streamlit as st
import pandas as pd
import io

st.title("Conciliación Bancaria vs Contabilidad - Pyme Colombia")

archivo_banco = st.file_uploader("Sube el archivo de extracto bancario (CSV)", type="csv")
archivo_contabilidad = st.file_uploader("Sube el archivo de libro contable (CSV)", type="csv")

if archivo_banco and archivo_contabilidad:
    banco_df = pd.read_csv(archivo_banco)
    contabilidad_df = pd.read_csv(archivo_contabilidad)

    banco_df['Monto'] = banco_df['Monto'].round(2)
    contabilidad_df['Monto'] = contabilidad_df['Monto'].round(2)

    banco_df['Clave'] = banco_df['Fecha'].astype(str) + '_' + banco_df['Monto'].astype(str)
    contabilidad_df['Clave'] = contabilidad_df['Fecha'].astype(str) + '_' + contabilidad_df['Monto'].astype(str)

    coincidencias = banco_df[banco_df['Clave'].isin(contabilidad_df['Clave'])]
    solo_banco = banco_df[~banco_df['Clave'].isin(contabilidad_df['Clave'])]
    solo_contabilidad = contabilidad_df[~contabilidad_df['Clave'].isin(banco_df['Clave'])]

    st.subheader("Coincidencias")
    st.dataframe(coincidencias)

    st.subheader("Solo en Banco")
    st.dataframe(solo_banco)

    st.subheader("Solo en Contabilidad")
    st.dataframe(solo_contabilidad)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        coincidencias.to_excel(writer, sheet_name="Coincidencias", index=False)
        solo_banco.to_excel(writer, sheet_name="Solo Banco", index=False)
        solo_contabilidad.to_excel(writer, sheet_name="Solo Contabilidad", index=False)
    output.seek(0)

    st.download_button(
        label="Descargar reporte de conciliación",
        data=output,
        file_name="reporte_conciliacion.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

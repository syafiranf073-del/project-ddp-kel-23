import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Laporan Keuangan", layout="wide")

file_data = "data_transaksi.csv"

def load_trx():
    if os.path.exists(file_data):
        return pd.read_csv(file_data).to_dict("records")
    return []

if "transaksi" not in st.session_state:
    st.session_state.transaksi = load_trx()

st.title("Laporan Pendapatan")

if not st.session_state.transaksi:
    st.info("Belum ada data transaksi.")
else:
    df = pd.DataFrame(st.session_state.transaksi)

    omzet = int(df["total"].sum())
    berat_total = df["berat"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pendapatan", f"Rp {omzet:,}".replace(",", "."))
    c2.metric("Total Berat", f"{berat_total:.1f} kg")
    c3.metric("Jumlah Order", len(df))

    st.subheader("Data Transaksi")
    st.dataframe(df, use_container_width=True, hide_index=True)

    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", csv_data, "laporan_laundry.csv", "text/csv")
import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Antrean Laundry", layout="wide")

file_data = "data_transaksi.csv"

def load_trx():
    if os.path.exists(file_data):
        return pd.read_csv(file_data).to_dict("records")
    return []

def save_trx(data):
    pd.DataFrame(data).to_csv(file_data, index=False)

if "transaksi" not in st.session_state:
    st.session_state.transaksi = load_trx()

st.title("Antrean Laundry")

if not st.session_state.transaksi:
    st.info("Antrean masih kosong.")
else:
    for i, item in enumerate(st.session_state.transaksi):
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2, 3, 2, 2])
            c1.markdown(f"**{item['id']}**<br>{item['nama']}", unsafe_allow_html=True)
            c2.write(f"{item['layanan']} ({item['berat']} kg)")
            c2.caption(f"Total: Rp {int(item['total']):,}".replace(",", "."))

            if item["status"] == "Proses":
                c3.warning("Proses")
                if c4.button("Selesai", key=f"btn_{i}"):
                    st.session_state.transaksi[i]["status"] = "Selesai"
                    save_trx(st.session_state.transaksi)
                    st.rerun()
            else:
                c3.success("Selesai")
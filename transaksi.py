import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Transaksi Baru", layout="wide")

file_data = "data_transaksi.csv"
harga_laundry = {
    "Cuci Kering": 7000,
    "Cuci Setrika": 9000,
    "Cuci Kilat": 15000,
    "Bed Cover": 18000
}

def load_trx():
    if os.path.exists(file_data):
        return pd.read_csv(file_data).to_dict("records")
    return []

def save_trx(data):
    pd.DataFrame(data).to_csv(file_data, index=False)

if "transaksi" not in st.session_state:
    st.session_state.transaksi = load_trx()

st.title("Input Transaksi")

with st.form("form_trx", clear_on_submit=True):
    nama = st.text_input("Nama Pelanggan")
    layanan = st.selectbox("Jenis Layanan", list(harga_laundry.keys()))
    berat = st.number_input("Berat (kg)", min_value=0.5, step=0.5, value=1.0)

    simpan = st.form_submit_button("Simpan Transaksi")

    if simpan:
        if not nama.strip():
            st.error("Nama pelanggan tidak boleh kosong.")
        else:
            satuan = harga_laundry[layanan]
            sub = int(satuan * berat)
            diskon = int(sub * 0.1) if berat >= 5 else 0
            total = sub - diskon

            no_urut = len(st.session_state.transaksi) + 1
            trx_baru = {
                "id": f"TRX-{no_urut:03d}",
                "nama": nama.strip(),
                "layanan": layanan,
                "harga_satuan": satuan,
                "berat": berat,
                "diskon": diskon,
                "total": total,
                "status": "Proses"
            }
            st.session_state.transaksi.append(trx_baru)
            save_trx(st.session_state.transaksi)
            
            st.success(f"Transaksi {trx_baru['id']} disimpan. Total: Rp {total:,}".replace(",", "."))
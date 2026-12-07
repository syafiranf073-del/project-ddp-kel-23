import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Input & Import Data", layout="wide")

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

st.title("Input Data Laundry")
tab_manual, tab_csv = st.tabs(["Manual", "Upload CSV"])

with tab_manual:
    nama = st.text_input("Nama Pelanggan")
    c1, c2 = st.columns(2)
    layanan = c1.selectbox("Layanan", list(harga_laundry.keys()))
    berat = c2.number_input("Berat Cucian (kg)", min_value=0.5, step=0.5, value=1.0)

    satuan = harga_laundry[layanan]
    subtotal = int(satuan * berat)
    diskon = int(subtotal * 0.1) if berat >= 5 else 0
    total = subtotal - diskon

    st.divider()
    st.write(f"Subtotal: Rp {subtotal:,}".replace(",", "."))
    if diskon > 0:
        st.write(f"Diskon 10%: Rp {diskon:,}".replace(",", "."))
    st.subheader(f"Total: Rp {total:,}".replace(",", "."))

    if st.button("Simpan"):
        if nama.strip() == "":
            st.warning("Isi nama pelanggan dulu.")
        else:
            no_urut = len(st.session_state.transaksi) + 1
            st.session_state.transaksi.append({
                "id": f"TRX-{no_urut:03d}",
                "nama": nama.strip(),
                "layanan": layanan,
                "harga_satuan": satuan,
                "berat": berat,
                "diskon": diskon,
                "total": total,
                "status": "Proses"
            })
            save_trx(st.session_state.transaksi)
            st.success(f"Data TRX-{no_urut:03d} berhasil disimpan.")

with tab_csv:
    st.write("Kolom CSV harus berisi: `nama`, `layanan`, `berat`")
    st.download_button("Download Template CSV", contoh_csv, "template_laundry.csv", "text/csv")

    file_upload = st.file_uploader("Pilih file CSV", type=["csv"])
    if file_upload is not None:
        try:
            df_in = pd.read_csv(file_upload)
            st.dataframe(df_in, use_container_width=True, hide_index=True)

            if st.button("Proses Import"):
                masuk = 0
                for _, row in df_in.iterrows():
                    nm = str(row.get("nama", "")).strip()
                    lyn = str(row.get("layanan", "")).strip()
                    try:
                        brt = float(row.get("berat", 0))
                    except ValueError:
                        continue

                    if nm and nm != "nan" and lyn in harga_laundry and brt > 0:
                        sat = harga_laundry[lyn]
                        sub = int(sat * brt)
                        dsk = int(sub * 0.1) if brt >= 5 else 0
                        no_urut = len(st.session_state.transaksi) + 1
                        
                        st.session_state.transaksi.append({
                            "id": f"TRX-{no_urut:03d}",
                            "nama": nm,
                            "layanan": lyn,
                            "harga_satuan": sat,
                            "berat": brt,
                            "diskon": dsk,
                            "total": sub - dsk,
                            "status": "Proses"
                        })
                        masuk += 1

                save_trx(st.session_state.transaksi)
                st.success(f"{masuk} data berhasil di-import.")
        except Exception as e:
            st.error(f"File error: {e}")
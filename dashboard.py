import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Laundry Wash", layout="wide")

file_csv = "data_transaksi.csv"
daftar_harga = {
    "Cuci Kering": 7000,
    "Cuci Setrika": 9000,
    "Cuci Kilat": 15000,
    "Bed Cover": 18000,
}

def format_rp(nominal):
    return f"Rp {int(nominal):,}".replace(",", ".")

def load_data():
    if os.path.exists(file_csv):
        return pd.read_csv(file_csv).to_dict("records")
    return []

def save_data(data):
    kolom = ["id", "nama", "layanan", "harga_satuan", "berat", "diskon", "total", "status"]
    pd.DataFrame(data, columns=kolom).to_csv(file_csv, index=False)

if "transaksi" not in st.session_state:
    st.session_state.transaksi = load_data()

data_trx = st.session_state.transaksi

# Navigasi sidebar
st.sidebar.title("Laundry Wash")
menu = st.sidebar.radio("Menu", ["Beranda", "Input Transaksi", "Antrean", "Laporan"])
st.sidebar.markdown("---")
st.sidebar.caption("Info: Cucian >= 5 kg otomatis diskon 10%")

if menu == "Beranda":
    st.title("Kasir Laundry Wash")
    
    jml_proses = len([x for x in data_trx if x["status"] == "Proses"])
    jml_selesai = len(data_trx) - jml_proses

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Order", len(data_trx))
    c2.metric("Diproses", jml_proses)
    c3.metric("Selesai", jml_selesai)

    st.subheader("Daftar Harga")
    for jenis, harga in daftar_harga.items():
        st.write(f"• {jenis} : {format_rp(harga)} / kg")

elif menu == "Input Transaksi":
    st.title("Input Transaksi")
    tab1, tab2 = st.tabs(["Input Manual", "Import CSV"])

    with tab1:
        nama = st.text_input("Nama Pelanggan")
        col1, col2 = st.columns(2)
        layanan = col1.selectbox("Layanan", list(daftar_harga.keys()))
        berat = col2.number_input("Berat (kg)", min_value=0.5, step=0.5, value=1.0)

        harga = daftar_harga[layanan]
        subtotal = int(harga * berat)
        diskon = int(subtotal * 0.1) if berat >= 5 else 0
        total = subtotal - diskon

        st.write(f"Subtotal: {format_rp(subtotal)}")
        if diskon > 0:
            st.write(f"Diskon (10%): -{format_rp(diskon)}")
        st.markdown(f"### Total: {format_rp(total)}")

        if st.button("Simpan"):
            if not nama.strip():
                st.error("Nama pelanggan wajib diisi.")
            else:
                id_baru = f"TRX-{len(data_trx) + 1:03d}"
                data_trx.append({
                    "id": id_baru,
                    "nama": nama.strip(),
                    "layanan": layanan,
                    "harga_satuan": harga,
                    "berat": berat,
                    "diskon": diskon,
                    "total": total,
                    "status": "Proses"
                })
                save_data(data_trx)
                st.success(f"Data tersimpan ({id_baru})")

    with tab2:
        st.write("Format kolom CSV wajib: `nama`, `layanan`, `berat`")
        
        template = "nama,layanan,berat\nBudi,Cuci Kering,3\nSiti,Cuci Setrika,6\n"
        st.download_button("Download Template CSV", template, "template_laundry.csv", "text/csv")

        uploaded = st.file_uploader("Upload file CSV", type=["csv"])
        if uploaded:
            try:
                df_in = pd.read_csv(uploaded)
                st.dataframe(df_in, use_container_width=True)

                if st.button("Import Data"):
                    berhasil = 0
                    for _, row in df_in.iterrows():
                        nm = str(row.get("nama", "")).strip()
                        lyn = str(row.get("layanan", "")).strip()
                        try:
                            brt = float(row.get("berat", 0))
                        except ValueError:
                            continue

                        if nm and nm != "nan" and lyn in daftar_harga and brt > 0:
                            hrg = daftar_harga[lyn]
                            sub = int(hrg * brt)
                            dsk = int(sub * 0.1) if brt >= 5 else 0
                            
                            data_trx.append({
                                "id": f"TRX-{len(data_trx) + 1:03d}",
                                "nama": nm,
                                "layanan": lyn,
                                "harga_satuan": hrg,
                                "berat": brt,
                                "diskon": dsk,
                                "total": sub - dsk,
                                "status": "Proses"
                            })
                            berhasil += 1
                    
                    save_data(data_trx)
                    st.success(f"{berhasil} transaksi berhasil ditambahkan.")
            except Exception as err:
                st.error(f"Gagal membaca file: {err}")

elif menu == "Antrean":
    st.title("Antrean Laundry")

    if not data_trx:
        st.info("Belum ada antrean.")
    else:
        filter_status = st.radio("Filter", ["Semua", "Proses", "Selesai"], horizontal=True)

        for idx, trx in enumerate(data_trx):
            if filter_status != "Semua" and trx["status"] != filter_status:
                continue

            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([2, 3, 2, 2])
                c1.markdown(f"**{trx['id']}**<br>{trx['nama']}", unsafe_allow_html=True)
                c2.write(f"{trx['layanan']} ({trx['berat']} kg)")
                c2.caption(f"Tagihan: {format_rp(trx['total'])}")
                
                if trx["status"] == "Proses":
                    c3.warning("Proses")
                    if c4.button("Selesai", key=f"done_{idx}"):
                        data_trx[idx]["status"] = "Selesai"
                        save_data(data_trx)
                        st.rerun()
                else:
                    c3.success("Selesai")

elif menu == "Laporan":
    st.title("Laporan Keuangan")

    if not data_trx:
        st.info("Belum ada data transaksi.")
    else:
        df_lap = pd.DataFrame(data_trx)

        c1, c2, c3 = st.columns(3)
        c1.metric("Omzet", format_rp(df_lap["total"].sum()))
        c2.metric("Total Berat", f"{df_lap['berat'].sum():.1f} kg")
        c3.metric("Total Transaksi", len(df_lap))

        st.subheader("Grafik Pendapatan")
        st.bar_chart(df_lap.groupby("layanan")["total"].sum())

        st.subheader("Detail Transaksi")
        st.dataframe(df_lap, use_container_width=True, hide_index=True)

        csv_out = df_lap.to_csv(index=False).encode("utf-8")
        st.download_button("Export CSV", csv_out, "laporan_laundry_wash.csv", "text/csv")
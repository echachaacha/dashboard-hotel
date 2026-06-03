import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Mengatur Tampilan Halaman Web (Mode Melebar)
st.set_page_config(
    page_title="Pembatalan Reservasi Hotel - BI Dashboard",
    page_icon="🏨",
    layout="wide"
)

# 2. Fungsi Membaca Data Gudang Hasil Olahan RapidMiner
@st.cache_data
def load_data():
    data = pd.read_csv("hotel_databersih.csv", sep=";")
    return data

# Memuat data ke aplikasi web
try:
    df = load_data()
    file_found = True
except FileNotFoundError:
    file_found = False

# 3. Menu Navigasi Samping (Sidebar)
with st.sidebar:
    st.title("🏨 BI Panel Control")
    st.caption("Kelompok 2 © 2026")
    st.write("---")
    menu = st.radio(
        "Pilih Halaman Analisis:",
        options=["Ringkasan Eksekutif", "Analisis Atribut Data", "Kalkulator Prediksi AI"]
    )
    st.write("---")
    st.markdown("""
    **Arsitektur BI:**
    - **Data Source:** Kaggle Dataset
    - **ETL & Processing:** RapidMiner
    - **Presentation Layer:** Streamlit
    """)

# JIKA FILE CSV BERHASIL DIBACA
if file_found:
    
    # 4. HALAMAN 1: RINGKASAN EKSEKUTIF
    if menu == "Ringkasan Eksekutif":
        st.title("📊 Dasbor Business Intelligence - Reservasi Hotel")
        st.markdown("Menampilkan metrik agregat riil hasil pemrosesan RapidMiner.")
        st.write("---")
        
        # Hitung metrik agregat
        total_rows = len(df)
        total_canceled = len(df[df['is_canceled'] == 1])
        total_checkin = len(df[df['is_canceled'] == 0])
        cancel_rate = (total_canceled / total_rows) * 100
        
        # Baris Kartu Metrik Utama
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric(label="Total Data Riset", value=f"{total_rows:,}")
        with m2:
            st.metric(label="Rasio Pembatalan (Target)", value=f"{cancel_rate:.1f}%", delta=f"{total_canceled:,} Kamar", delta_color="inverse")
        with m3:
            st.metric(label="Rasio Terlaksana (Check-in)", value=f"{(total_checkin/total_rows)*100:.1f}%", delta=f"{total_checkin:,} Kamar")
        with m4:
            st.metric(label="Akar Utama Model", value="Deposit Type", delta="Decision Tree")
            
        st.write("---")
        
        # BARIS GRAFIK KELOMPOK 1 (Pie & Deposit)
        g1, g2 = st.columns(2)
        with g1:
            st.subheader("📈 Proporsi Realisasi vs Pembatalan")
            fig_pie = px.pie(df, names='is_canceled', hole=0.4, color_discrete_sequence=['#2ecc71', '#e74c3c'])
            st.plotly_chart(fig_pie, key="pie_chart", width="stretch")
            st.caption("Gambar 2: Persentase perbandingan data check-in (0) dan batal (1).")
        with g2:
            st.subheader("📊 Distribusi Pembatalan per Tipe Deposit")
            fig_bar = px.histogram(df, x='deposit_type', color='is_canceled', barmode='group', color_discrete_map={0: '#2ecc71', 1: '#e74c3c'})
            st.plotly_chart(fig_bar, key="deposit_chart", width="stretch")
            st.caption("Gambar 4: Analisis volume pembatalan pada kebijakan jaminan.")

        st.write("---")

        # BARIS GRAFIK KELOMPOK 2 (Tren Waktu & Segmentasi Pasar)
        g3, g4 = st.columns(2)
        with g3:
            st.subheader("📉 Tren Pembatalan Berdasarkan Bulan Kedatangan")
            if 'arrival_date_month' in df.columns:
                df_bulan = df.groupby(['arrival_date_month', 'is_canceled']).size().reset_index(name='Jumlah Total')
                bulan_order = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
                fig_line = px.line(df_bulan, x='arrival_date_month', y='Jumlah Total', color='is_canceled', category_orders={"arrival_date_month": bulan_order}, color_discrete_map={0: '#2ecc71', 1: '#e74c3c'}, markers=True)
                st.plotly_chart(fig_line, key="line_chart", width="stretch")
            else:
                st.info("Kolom 'arrival_date_month' tidak ditemukan.")
            st.caption("Gambar 5: Tren naik turunnya volume reservasi per bulan.")
        with g4:
            st.subheader("📊 Top Segmen Pasar dengan Risiko Pembatalan")
            if 'market_segment' in df.columns:
                fig_market = px.histogram(df, y='market_segment', color='is_canceled', barmode='stack', color_discrete_map={0: '#2ecc71', 1: '#e74c3c'}, orientation='h')
                st.plotly_chart(fig_market, key="market_chart", width="stretch")
            else:
                st.info("Kolom 'market_segment' tidak ditemukan.")
            st.caption("Gambar 6: Distribusi status pemesanan berdasarkan segmen.")

    # 5. HALAMAN 2: ANALISIS ATRIBUT DATA
    elif menu == "Analisis Atribut Data":
        st.title("🔍 Tren Analisis Atribut Kedatangan Pelanggan")
        st.markdown("Membedah karakteristik variabel utama yang mempengaruhi keputusan pembatalan.")
        st.write("---")
        
        st.subheader("📉 Hubungan Jarak Waktu Pemesanan (Lead Time) dengan Risiko Pembatalan")
        if 'lead_time' in df.columns:
            fig_hist = px.histogram(df, x='lead_time', color='is_canceled', nbins=50, color_discrete_map={0: '#2ecc71', 1: '#e74c3c'}, barmode='overlay', labels={'lead_time': 'Lead Time (Hari)', 'is_canceled': 'Status'})
            st.plotly_chart(fig_hist, key="hist_lead_time", width="stretch")
            st.info("💡 Interpretasi BI: Jarak booking yang lama (ke arah kanan) memiliki tumpukan area merah yang tinggi akibat risiko ketidakpastian.")
        else:
            st.error("Kolom 'lead_time' tidak ditemukan.")

    # 6. HALAMAN 3: KALKULATOR PREDIKSI AI
    else:
        st.title("🔮 Kalkulator Pendukung Keputusan (Decision Support System)")
        st.markdown("Menjalankan logika prediksi instan berdasarkan rule hasil training RapidMiner.")
        st.write("---")
        
        st.subheader("📥 Input Parameter Data Pelanggan Baru")
        pilihan_deposit = df['deposit_type'].unique() if 'deposit_type' in df.columns else ["No-Deposit", "Non-Refund", "Refundable"]
        max_lead_time = int(df['lead_time'].max()) if 'lead_time' in df.columns else 365
        
        input_deposit = st.selectbox("1. Pilih Tipe Deposit (deposit_type):", options=pilihan_deposit)
        # Perbaikan Kurung Tutup Sempurna di bawah ini:
        input_lead = st.slider("2. Masukkan Jarak Hari Pemesanan (lead_time):", min_value=0, max_value=max_lead_time, value=30)
        st.write("---")
        
        # Logika aturan pohon keputusan
        is_canceled_pred = 0
        if input_deposit == "Non-Refund":
            is_canceled_pred = 1
        elif input_deposit == "No-Deposit" and input_lead > 150:
            is_canceled_pred = 1
            
        if st.button("Hitung Probabilitas Risiko"):
            st.subheader("🔮 Output Hasil Keputusan Sistem AI:")
            if is_canceled_pred == 1:
                st.error("⚠️ HASIL PREDIKSI: RESERVASI INI BERISIKO TINGGI UNTUK BATAL (is_canceled = 1)")
            else:
                st.success("✅ HASIL PREDIKSI: RESERVASI AMAN / AKAN CHECK-IN (is_canceled = 0)")

else:
    st.error("❌ File 'hotel_databersih.csv' tidak ditemukan!")
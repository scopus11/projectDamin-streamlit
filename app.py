import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from groq import Groq

# =====================================================
# CONFIG
# =====================================================

st.set_page_config(
    page_title="Dashboard Kemiskinan Jawa Barat",
    page_icon="📊",
    layout="wide"
)

# Warna tetap untuk setiap kategori cluster
# biar konsisten di semua chart (Maju = hijau, dst)
COLOR_CLUSTER = {
    "Maju": "#2ecc71",
    "Berkembang": "#f1c40f",
    "Rentan Kemiskinan": "#e74c3c"
}

# CSS sederhana untuk header custom
st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #1e3c72, #2a5298);
    padding: 1.8rem;
    border-radius: 12px;
    color: white;
    text-align: center;
    margin-bottom: 1.5rem;
}
.main-header h1 {
    margin-bottom: 0.2rem;
}
.main-header p {
    margin: 0;
    opacity: 0.85;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    return pd.read_csv("dataset_final_jabar.csv")

# df = data lengkap semua tahun (dipakai untuk analisis lintas tahun)
# df_filter = data yang sudah difilter sesuai tahun pilihan user
df = load_data()
df_filter = df.copy()

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("📊 Dashboard Kemiskinan")

menu = st.sidebar.radio(
    "Pilih Menu",
    [
        "Overview",
        "Analisis Cluster",
        "Peta Interaktif",
        "Prediksi Kemiskinan",
        "Simulasi Prediksi",
        "Perubahan Cluster",
        "Kesimpulan"
    ]
)

# =====================================================
# FILTER TAHUN
# =====================================================

tahun = st.sidebar.selectbox(
    "Pilih Tahun",
    sorted(df_filter['tahun'].unique())
)

df_filter = df_filter[
    df_filter['tahun'] == tahun
]

st.sidebar.markdown("---")
st.sidebar.download_button(
    label="⬇️ Unduh Data Tahun Ini (CSV)",
    data=df_filter.to_csv(index=False),
    file_name=f"data_kemiskinan_jabar_{tahun}.csv",
    mime="text/csv"
)

# =====================================================
# OVERVIEW
# =====================================================

if menu == "Overview":

    st.markdown("""
    <div class="main-header">
        <h1>📊 Dashboard Kemiskinan Jawa Barat</h1>
        <p>K-Means Clustering & Multiple Linear Regression (2017–2024)</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    Dashboard hasil analisis **K-Means Clustering**
    dan **Multiple Linear Regression**
    untuk pemetaan kemiskinan Kabupaten/Kota di Jawa Barat.
    """)

    with st.expander("ℹ️ Tentang Data & Metodologi"):
        st.markdown("""
        - **Sumber data**: BPS dan Open Data Jabar (2010–2024)
        - **Cakupan**: 27 kabupaten/kota di Jawa Barat
        - **Clustering**: K-Means untuk mengelompokkan wilayah
          berdasarkan kondisi kemiskinan dan kesejahteraan
        - **Prediksi**: Multiple Linear Regression untuk
          memperkirakan Indeks Keparahan Kemiskinan
        """)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Jumlah Data",
        len(df_filter)
    )

    col2.metric(
        "Jumlah Wilayah",
        df_filter['nama_kabupaten_kota'].nunique()
    )

    col3.metric(
        "Periode",
        "2017-2024"
    )

    col4.metric(
        "Jumlah Cluster",
        df_filter['kategori_cluster'].nunique()
    )

    st.subheader("Preview Dataset")

    st.dataframe(
        df_filter.head(),
        width="stretch"
    )
    st.subheader("Distribusi Cluster")

    cluster_count = (
        df_filter['kategori_cluster']
        .value_counts()
        .reset_index()
    )

    cluster_count.columns = [
        'Cluster',
        'Jumlah'
    ]

    fig = px.pie(
        cluster_count,
        names='Cluster',
        values='Jumlah',
        color='Cluster',
        color_discrete_map=COLOR_CLUSTER
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.subheader(
    "Top 10 Wilayah dengan Indeks Keparahan Kemiskinan Tertinggi"
    )

    top10 = (
        df_filter
        .sort_values(
            "indeks_keparahan_kemiskinan",
            ascending=False
        )
        .head(10)
    )

    fig_top10 = px.bar(
        top10,
        x="indeks_keparahan_kemiskinan",
        y="nama_kabupaten_kota",
        orientation="h",
        color="indeks_keparahan_kemiskinan",
        title="Top 10 Wilayah"
    )

    st.plotly_chart(
        fig_top10,
        width="stretch"
    )

# =====================================================
# ANALISIS CLUSTER
# =====================================================

elif menu == "Analisis Cluster":

    st.title("📍 Analisis Cluster Wilayah")

    cluster_count = (
        df_filter['kategori_cluster']
        .value_counts()
        .reset_index()
    )

    cluster_count.columns = [
        'Cluster',
        'Jumlah'
    ]

    col1, col2 = st.columns(2)

    with col1:

        fig_bar = px.bar(
            cluster_count,
            x='Cluster',
            y='Jumlah',
            color='Cluster',
            color_discrete_map=COLOR_CLUSTER,
            title='Jumlah Data per Cluster'
        )

        st.plotly_chart(
            fig_bar,
            width="stretch"
        )
    with col2:

        fig_pie = px.pie(
            cluster_count,
            names='Cluster',
            values='Jumlah',
            color='Cluster',
            color_discrete_map=COLOR_CLUSTER,
            title='Proporsi Cluster'
        )

        st.plotly_chart(
            fig_pie,
            width="stretch"
        )

    st.subheader("Visualisasi PCA")

    fig_pca = px.scatter(
        df_filter,
        x='PCA1',
        y='PCA2',
        color='kategori_cluster',
        color_discrete_map=COLOR_CLUSTER,
        hover_name='nama_kabupaten_kota',
        title='Visualisasi Cluster dengan PCA'
    )

    st.plotly_chart(
        fig_pca,
        width="stretch"
    )

    st.subheader("Profil Cluster")

    fitur = [
        'jumlah_penduduk_miskin',
        'persentase_penduduk_miskin',
        'persentase_pengangguran',
        'usia_harapan_hidup',
        'harapan_lama_sekolah',
        'jumlah_rs',
        'jumlah_puskesmas',
        'indeks_keparahan_kemiskinan'
    ]

    profile = (
        df_filter.groupby('kategori_cluster')[fitur]
        .mean()
        .round(2)
    )

    st.dataframe(
        profile,
        width="stretch"
    )
    st.subheader("Interpretasi Cluster")

    col1,col2,col3 = st.columns(3)

    with col1:
        st.success("""
        Maju

        Kemiskinan relatif rendah,
        fasilitas kesehatan lebih baik,
        kualitas hidup lebih tinggi.
        """)

    with col2:
        st.warning("""
        Berkembang

        Kondisi menengah,
        masih membutuhkan peningkatan
        fasilitas dan kesejahteraan.
        """)

    with col3:
        st.error("""
        Rentan Kemiskinan

        Tingkat kemiskinan lebih tinggi,
        perlu menjadi prioritas intervensi.
        """)

    # ==========================================
    # PERBANDINGAN ANTAR WILAYAH (RADAR CHART)
    # ==========================================

    st.markdown("---")
    st.subheader("🆚 Perbandingan Antar Wilayah")
    st.caption("Pilih dua wilayah untuk membandingkan profil kemiskinannya")

    daftar_wilayah = sorted(df_filter['nama_kabupaten_kota'].unique())

    col1, col2 = st.columns(2)
    with col1:
        wilayah1 = st.selectbox("Wilayah 1", daftar_wilayah, index=0)
    with col2:
        wilayah2 = st.selectbox(
            "Wilayah 2",
            daftar_wilayah,
            index=1 if len(daftar_wilayah) > 1 else 0
        )

    fitur_radar = [
        'persentase_penduduk_miskin',
        'persentase_pengangguran',
        'usia_harapan_hidup',
        'harapan_lama_sekolah',
        'jumlah_rs'
    ]

    data1 = df_filter[df_filter['nama_kabupaten_kota'] == wilayah1][fitur_radar].iloc[0]
    data2 = df_filter[df_filter['nama_kabupaten_kota'] == wilayah2][fitur_radar].iloc[0]

    fig_radar = go.Figure()

    fig_radar.add_trace(go.Scatterpolar(
        r=data1,
        theta=fitur_radar,
        fill='toself',
        name=wilayah1
    ))

    fig_radar.add_trace(go.Scatterpolar(
        r=data2,
        theta=fitur_radar,
        fill='toself',
        name=wilayah2
    ))

    fig_radar.update_layout(
        title=f"Perbandingan {wilayah1} vs {wilayah2}"
    )

    st.plotly_chart(
        fig_radar,
        width="stretch"
    )

    st.caption(
        "Catatan: skala tiap sumbu berbeda satuan, "
        "jadi bentuk radar lebih cocok dibaca sebagai pola relatif, bukan nilai absolut."
    )

# =====================================================
# PETA INTERAKTIF
# =====================================================
elif menu == "Peta Interaktif":

    st.title("🗺️ Peta Interaktif Kemiskinan Jawa Barat")
    st.info(
        """
        Peta interaktif menampilkan persebaran
        kategori cluster kemiskinan pada
        kabupaten/kota di Jawa Barat.

        Klik marker untuk melihat detail wilayah.
        """
    )

    with st.spinner("Memuat peta..."):
        with open(
            "peta_kemiskinan_jabar.html",
            "r",
            encoding="utf-8"
        ) as f:

            html = f.read()

    st.components.v1.html(
        html,
        height=700,
        scrolling=True
    )

# =====================================================
# PREDIKSI KEMISKINAN
# =====================================================

elif menu == "Prediksi Kemiskinan":

    st.title("📈 Evaluasi Model Prediksi")

    col1,col2,col3 = st.columns(3)

    col1.metric(
        "MAE",
        "0.0796"
    )

    col2.metric(
        "RMSE",
        "0.1063"
    )

    col3.metric(
        "R²",
        "0.5365"
    )

    hasil = pd.DataFrame({

        'Model':[
            'Multiple Linear Regression',
            'Random Forest'
        ],

        'MAE':[
            0.0796,
            0.0867
        ],

        'RMSE':[
            0.1063,
            0.1165
        ],

        'R²':[
            0.5365,
            0.4432
        ]
    })

    st.subheader("Perbandingan Model")

    st.dataframe(
        hasil,
        width="stretch"
    )

    st.success(
        "Model terbaik: Multiple Linear Regression"
    )

    st.subheader(
        "Pengaruh Variabel terhadap Kemiskinan"
    )

    importance = pd.DataFrame({

        'Variabel':[
            'Persentase Penduduk Miskin',
            'Usia Harapan Hidup',
            'Jumlah RS',
            'Persentase Pengangguran',
            'Jumlah Puskesmas',
            'Jumlah Penduduk Miskin',
            'Harapan Lama Sekolah'
        ],

        'Koefisien':[
            0.132369,
            0.044905,
            0.006742,
            0.001379,
            -0.000682,
            -0.003887,
            -0.007150
        ]
    })

    fig_coef = px.bar(
        importance,
        x='Koefisien',
        y='Variabel',
        orientation='h',
        title='Koefisien Regresi'
    )

    st.plotly_chart(
        fig_coef,
        width="stretch"
    )

    st.info(
        """
        Persentase Penduduk Miskin merupakan
        variabel yang memiliki pengaruh paling besar
        terhadap Indeks Keparahan Kemiskinan.
        """
    )

    # ==========================================
    # ACTUAL VS PREDICTED
    # ==========================================

    pred = pd.read_csv(
        "hasil_prediksi.csv"
    )

    st.subheader(
        "Actual vs Predicted"
    )

    fig_pred = px.scatter(
        pred,
        x="aktual",
        y="prediksi",
        title="Perbandingan Nilai Aktual dan Prediksi"
    )

    fig_pred.add_shape(
        type="line",
        x0=pred["aktual"].min(),
        y0=pred["aktual"].min(),
        x1=pred["aktual"].max(),
        y1=pred["aktual"].max()
    )

    st.plotly_chart(
        fig_pred,
        width="stretch"
    )
    st.info(
        """
        Sebagian besar titik berada di sekitar garis diagonal.
        Hal ini menunjukkan bahwa model mampu memprediksi
        pola data dengan cukup baik.
        """
    )

    # ==========================================
    # RESIDUAL PLOT
    # ==========================================

    pred["residual"] = (
        pred["aktual"]
        - pred["prediksi"]
    )

    st.subheader(
        "Residual Plot"
    )

    fig_res = px.scatter(
        pred,
        x="prediksi",
        y="residual",
        title="Residual Plot"
    )

    st.plotly_chart(
        fig_res,
        width="stretch"
    )
    st.info(
        """
        Residual tersebar di sekitar nol tanpa pola yang sangat ekstrem,
        menunjukkan model memiliki performa yang cukup stabil.
        """
    )

# =====================================================
# SIMULASI PREDIKSI (INTERAKTIF)
# =====================================================

elif menu == "Simulasi Prediksi":

    st.title("🔮 Simulasi Prediksi Kemiskinan")
    st.caption(
        "Geser slider untuk melihat estimasi Indeks Keparahan Kemiskinan, "
        "dihitung langsung dari model & scaler asli hasil training (bukan rumus manual)."
    )

    import joblib
    FITUR_REGRESI = [
        "jumlah_penduduk_miskin",
        "persentase_penduduk_miskin",
        "persentase_pengangguran",
        "usia_harapan_hidup",
        "harapan_lama_sekolah",
        "jumlah_rs",
        "jumlah_puskesmas"
    ]

    try:
        scaler_regresi = joblib.load("scaler_regresi.pkl")
        model_regresi = joblib.load("model_regresi.pkl")
    except FileNotFoundError:
        st.error(
            "File `scaler_regresi.pkl` atau `model_regresi.pkl` belum ditemukan. "
            "Pastikan dua file ini sudah diekspor dari notebook training "
            "dan diletakkan di folder yang sama dengan app.py."
        )
        st.stop()

    col1, col2 = st.columns(2)

    with col1:
        persen_miskin = st.slider("Persentase Penduduk Miskin (%)", 0.0, 20.0, 8.0)
        usia_harapan = st.slider("Usia Harapan Hidup", 60.0, 75.0, 70.0)
        jumlah_rs = st.slider("Jumlah RS", 0, 20, 5)
        persen_pengangguran = st.slider("Persentase Pengangguran (%)", 0.0, 15.0, 5.0)

    with col2:
        jumlah_puskesmas = st.slider("Jumlah Puskesmas", 0, 50, 20)
        jumlah_penduduk_miskin = st.slider("Jumlah Penduduk Miskin (ribu)", 0, 500, 100)
        harapan_sekolah = st.slider("Harapan Lama Sekolah", 5.0, 15.0, 12.0)

    # Susun input sesuai urutan FITUR_REGRESI, lalu scaling
    # dan prediksi pakai objek scaler & model ASLI (bukan hitung manual)
    input_df = pd.DataFrame([{
        "persentase_penduduk_miskin": persen_miskin,
        "usia_harapan_hidup": usia_harapan,
        "jumlah_rs": jumlah_rs,
        "persentase_pengangguran": persen_pengangguran,
        "jumlah_puskesmas": jumlah_puskesmas,
        "jumlah_penduduk_miskin": jumlah_penduduk_miskin,
        "harapan_lama_sekolah": harapan_sekolah
    }])[FITUR_REGRESI]

    input_scaled = scaler_regresi.transform(input_df)
    estimasi = model_regresi.predict(input_scaled)[0]

    st.metric(
        "Estimasi Indeks Keparahan Kemiskinan",
        round(estimasi, 4)
    )

    # Ambang batas dihitung dari titik tengah rata-rata
    # indeks_keparahan_kemiskinan tiap cluster (hasil notebook):
    # Maju = 0.163, Berkembang = 0.312, Rentan Kemiskinan = 0.350
    if estimasi >= 0.33:
        st.error("Estimasi mendekati rata-rata profil cluster Rentan Kemiskinan (≈0.35).")
    elif estimasi >= 0.24:
        st.warning("Estimasi mendekati rata-rata profil cluster Berkembang (≈0.31).")
    else:
        st.success("Estimasi mendekati rata-rata profil cluster Maju (≈0.16).")

# =====================================================
# PERUBAHAN CLUSTER ANTAR TAHUN
# =====================================================

elif menu == "Perubahan Cluster":

    st.title("🔄 Perubahan Cluster Antar Tahun")
    st.caption(
        "Menampilkan wilayah mana yang berpindah cluster "
        "antara dua tahun yang dipilih (menggunakan seluruh data, bukan filter tahun di sidebar)."
    )

    daftar_tahun = sorted(df['tahun'].unique())

    col1, col2 = st.columns(2)
    with col1:
        tahun_awal = st.selectbox("Tahun Awal", daftar_tahun, index=0)
    with col2:
        tahun_akhir = st.selectbox("Tahun Akhir", daftar_tahun, index=len(daftar_tahun) - 1)

    data_awal = df[df['tahun'] == tahun_awal][['nama_kabupaten_kota', 'kategori_cluster']]
    data_akhir = df[df['tahun'] == tahun_akhir][['nama_kabupaten_kota', 'kategori_cluster']]

    merged = data_awal.merge(
        data_akhir,
        on='nama_kabupaten_kota',
        suffixes=('_awal', '_akhir')
    )

    if merged.empty:
        st.info("Tidak ada data yang bisa dibandingkan untuk dua tahun ini.")
    else:
        transisi = (
            merged
            .groupby(['kategori_cluster_awal', 'kategori_cluster_akhir'])
            .size()
            .reset_index(name='jumlah')
        )

        # Pisahkan node jadi 2 kolom: kiri = cluster tahun awal, kanan = cluster tahun akhir.
        # Ini penting agar wilayah yang TIDAK berpindah cluster (misal Maju -> Maju)
        # tetap tergambar sebagai alur lurus, bukan "loop" yang membingungkan.
        urutan_cluster = list(COLOR_CLUSTER.keys())  # Maju, Berkembang, Rentan Kemiskinan

        label_awal = [f"{c} ({tahun_awal})" for c in urutan_cluster]
        label_akhir = [f"{c} ({tahun_akhir})" for c in urutan_cluster]
        all_labels = label_awal + label_akhir
        idx_node = {label: i for i, label in enumerate(all_labels)}

        source_idx = transisi['kategori_cluster_awal'].map(
            lambda c: idx_node[f"{c} ({tahun_awal})"]
        )
        target_idx = transisi['kategori_cluster_akhir'].map(
            lambda c: idx_node[f"{c} ({tahun_akhir})"]
        )

        node_colors = [COLOR_CLUSTER[c] for c in urutan_cluster] * 2
        y_posisi = [0.15, 0.5, 0.85]  # sebaran vertikal tiap cluster

        fig_sankey = go.Figure(go.Sankey(
            arrangement="fixed",
            textfont=dict(
                color="#1a1a1a",
                size=14,
                family="Arial Black, Arial, sans-serif"
            ),
            node=dict(
                label=all_labels,
                color=node_colors,
                pad=30,
                thickness=18,
                line=dict(color="white", width=1),
                # Node digeser sedikit ke dalam (bukan mepet 0 / 1) agar
                # label punya ruang kosong di kiri-kanan, tidak numpuk di atas pita.
                x=[0.08] * 3 + [0.92] * 3,
                y=y_posisi + y_posisi
            ),
            link=dict(
                source=source_idx,
                target=target_idx,
                value=transisi['jumlah'],
                color="rgba(160,160,160,0.3)"
            )
        ))

        fig_sankey.update_layout(
            title=f"Perpindahan Cluster: {tahun_awal} → {tahun_akhir}",
            height=520,
            margin=dict(l=170, r=170, t=60, b=20)
        )

        st.plotly_chart(
            fig_sankey,
            width="stretch"
        )

        st.subheader("Wilayah yang Berpindah Cluster")

        berpindah = merged[
            merged['kategori_cluster_awal'] != merged['kategori_cluster_akhir']
        ]

        if berpindah.empty:
            st.success("Tidak ada wilayah yang berpindah cluster pada periode ini.")
        else:
            st.dataframe(
                berpindah.rename(columns={
                    'nama_kabupaten_kota': 'Wilayah',
                    'kategori_cluster_awal': f'Cluster {tahun_awal}',
                    'kategori_cluster_akhir': f'Cluster {tahun_akhir}'
                }),
                width="stretch"
            )

# =====================================================
# KESIMPULAN & ANALISIS AI (INTEGRASI GROQ + TABEL)
# =====================================================

elif menu == "Kesimpulan":

    st.title("📌 Kesimpulan & Analisis AI")

    # --- Bagian Ringkasan Statis ---
    st.header(f"Ringkasan Hasil Analisis Statis (Tahun {tahun})")
    
    st.subheader("Clustering Kabupaten/Kota Jawa Barat")
    st.markdown("Analisis K-Means Clustering berhasil mengelompokkan kabupaten/kota di Jawa Barat menjadi tiga kategori: Maju, Berkembang, dan Rentan Kemiskinan.")

    # Hitung distribusi cluster secara dinamis berdasarkan tahun pilihan untuk bahan prompt AI
    cluster_count = df_filter['kategori_cluster'].value_counts()
    rentan_val = cluster_count.get("Rentan Kemiskinan", 0)
    berkembang_val = cluster_count.get("Berkembang", 0)
    maju_val = cluster_count.get("Maju", 0)

    st.markdown(f"""
    **Distribusi data pada tahun {tahun}:**
    - Rentan Kemiskinan : {rentan_val} wilayah
    - Berkembang : {berkembang_val} wilayah
    - Maju : {maju_val} wilayah
    """)

    st.markdown("---")
    
    # Membuat Tabel Evaluasi Model Sesuai Contoh Gambar
    st.subheader("Hasil Prediksi Kemiskinan")
    st.markdown("Dua model regresi diuji untuk memprediksi Indeks Keparahan Kemiskinan:")

    # Membuat Data untuk Tabel Evaluasi
    data_evaluasi = {
        "Model": ["Multiple Linear Regression", "Random Forest"],
        "MAE": [0.0796, 0.0867],
        "RMSE": [0.1063, 0.1165],
        "R²": [0.5365, 0.4432]
    }
    df_evaluasi = pd.DataFrame(data_evaluasi)
    
    # Menampilkan data dalam bentuk Tabel Statis yang Rapi
    st.table(df_evaluasi)
    
    st.markdown("*Berdasarkan hasil evaluasi, Multiple Linear Regression memberikan kinerja terbaik pada dataset ini.*")

    st.markdown("---")

    # --- Bagian Faktor Berpengaruh ---
    st.subheader("Faktor yang Paling Berpengaruh")
    st.markdown("Hasil analisis menunjukkan bahwa:")
    st.markdown("📌 **Persentase Penduduk Miskin**")
    st.markdown("merupakan variabel yang memiliki pengaruh terbesar terhadap Indeks Keparahan Kemiskinan.")
    st.markdown("Selain itu, variabel:")
    st.markdown("""
    - Usia Harapan Hidup
    - Harapan Lama Sekolah
    - Jumlah Fasilitas Kesehatan
    """)
    st.markdown("juga memberikan kontribusi terhadap kondisi kemiskinan.")

    # --- Bagian Integrasi Groq API ---
    st.markdown("---")
    st.subheader("🤖 Analisis & Rekomendasi Kebijakan AI (Groq)")
    st.caption("Klik tombol di bawah untuk meminta AI memberikan analisis mendalam dan rekomendasi aksi nyata berdasarkan data tahun yang dipilih.")

    # Mengambil API KEY dari Streamlit Secrets
    groq_api_key = st.secrets.get("GROQ_API_KEY", "")

    # Menyusun konteks data dari visualisasi dashboard untuk dikirim ke LLM
    prompt_context = f"""
    Kamu adalah pakar ekonomi makro dan analis kebijakan sosial senior yang berfokus pada pengentasan kemiskinan di Jawa Barat, Indonesia.
    Berikan analisis yang tajam, kritis, dan rekomendasi konkret (actionable) berbasis data berikut dalam Bahasa Indonesia.
    Gunakan beberapa paragraf pendek atau poin terstruktur yang rapi.

    DATA SITUASI KEMISKINAN TAHUN {tahun}:
    - Total Wilayah Dianalisis: {df_filter['nama_kabupaten_kota'].nunique()} Kabupaten/Kota
    - Distribusi Cluster K-Means: {rentan_val} wilayah Rentan Kemiskinan, {berkembang_val} wilayah Berkembang, dan {maju_val} wilayah Maju.
    - Berdasarkan model Multiple Linear Regression, variabel 'Persentase Penduduk Miskin' memiliki pengaruh terbesar (koefisien positif tertinggi) terhadap Indeks Keparahan Kemiskinan, disusul oleh 'Usia Harapan Hidup' dan 'Harapan Lama Sekolah'.

    Tolong berikan analisis komprehensif yang mencakup:
    1. Evaluasi singkat mengenai kondisi kemiskinan Jawa Barat pada tahun {tahun} berdasarkan komposisi clusternya.
    2. Strategi taktis untuk menekan Indeks Keparahan Kemiskinan berdasarkan variabel yang paling berpengaruh.
    3. Rekomendasi program kerja nyata untuk pemerintah daerah khususnya bagi wilayah yang masuk kategori 'Rentan Kemiskinan'.
    """

    # Membuat Layout Tombol & Pilihan Model
    col_btn, col_model = st.columns([2, 1])
    with col_model:
        groq_model = st.selectbox(
            "Pilih Model AI",
            ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"],
            label_visibility="collapsed"
        )
    with col_btn:
        analyze_clicked = st.button("✨ Generate Rekomendasi Kebijakan AI", use_container_width=True)

    # Inisialisasi session state untuk menyimpan hasil generate AI agar tidak hilang saat re-run
    if "kemiskinan_ai_analysis" not in st.session_state:
        st.session_state["kemiskinan_ai_analysis"] = None

    if analyze_clicked:
        if not groq_api_key:
            st.warning("⚠️ GROQ_API_KEY belum dikonfigurasi. Tambahkan terlebih dahulu di Settings aplikasi platform deploy Anda (Secrets).")
        else:
            try:
                from groq import Groq
                client = Groq(api_key=groq_api_key)

                with st.spinner("🧠 AI sedang merumuskan rekomendasi kebijakan sosial..."):
                    response = client.chat.completions.create(
                        model=groq_model,
                        messages=[
                            {
                                "role": "system",
                                "content": "Kamu adalah analis kebijakan publik senior yang ahli dalam pengentasan kemiskinan regional di Indonesia."
                            },
                            {
                                "role": "user",
                                "content": prompt_context
                            }
                        ],
                        temperature=0.7,
                        max_tokens=1200,
                    )
                    # Menyimpan hasil ke session state
                    st.session_state["kemiskinan_ai_analysis"] = {
                        "text": response.choices[0].message.content,
                        "model": groq_model,
                        "tokens": response.usage.total_tokens
                    }

            except Exception as e:
                st.error(f"Terjadi kesalahan saat menghubungi Groq API: {str(e)}")

    # Menampilkan hasil analisis AI
    if st.session_state["kemiskinan_ai_analysis"]:
        result = st.session_state["kemiskinan_ai_analysis"]
        st.markdown("### 📋 Hasil Analisis Pakar AI:")

        st.info(result["text"])
        
        st.caption(f"Dianalisis menggunakan model: `{result['model']}` | Total penggunaan token: {result['tokens']}")
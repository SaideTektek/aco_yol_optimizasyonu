import pandas as pd
import streamlit as st
import folium
from streamlit_folium import st_folium

from src.aco import aco
from src.maps import koordinat_al, surus_matrisi

st.set_page_config(page_title="Konya Yemek Dağıtımı", layout="wide")
st.title("Konya Yurt Yemek Dağıtımı - ACO Rota Optimizasyonu")

try:
    API_KEY = st.secrets["GOOGLE_MAPS_API_KEY"]
except Exception:
    st.error("`.streamlit/secrets.toml` içine GOOGLE_MAPS_API_KEY ekleyin.")
    st.stop()

adresler = pd.read_csv("data/noktalar.csv")["adres"].dropna().tolist()


tur = "Yol (driving)"


@st.cache_data
def veri(adresler, tur):
    p = koordinat_al(API_KEY, adresler)
    D = surus_matrisi(API_KEY, p)
    return p, D


with st.sidebar:
    karinca = st.slider("Karınca sayısı", 5, 100, 20)
    iterasyon = st.slider("İterasyon sayısı", 10, 500, 100)
    alfa = st.slider("α (feromon etkisi)", 0.1, 5.0, 1.0)
    beta = st.slider("β (mesafe etkisi)", 0.1, 8.0, 3.0)
    rho = st.slider("Buharlaşma oranı", 0.05, 0.95, 0.5)
    basla = st.button("Algoritmayı başlat", type="primary")

if len(adresler) < 3:
    st.warning("data/noktalar.csv içine en az 3 adres yazın.")
    st.stop()

noktalar, D = veri(adresler, tur)
st.subheader("Noktalar")
st.dataframe(pd.DataFrame(noktalar))
with st.expander("Mesafe matrisi (km)"):
    st.dataframe(pd.DataFrame(D, index=adresler, columns=adresler).round(2))

if basla:
    st.session_state.sonuc = (tur, aco(D, karinca, iterasyon, alfa, beta, rho))

if "sonuc" in st.session_state and st.session_state.sonuc[0] == tur:
    rota, uzunluk, gecmis = st.session_state.sonuc[1]
    kapali = rota + [rota[0]]
    st.metric("En kısa tur", f"{uzunluk:.2f} km")
    st.write(" → ".join(noktalar[i]["ad"] for i in kapali))
    harita = folium.Map(location=[noktalar[0]["lat"], noktalar[0]["lng"]], zoom_start=13)
    for sira, i in enumerate(rota):
        p = noktalar[i]
        folium.Marker([p["lat"], p["lng"]], tooltip=f"{sira}. {p['ad']}",
                      icon=folium.Icon(color="red" if sira == 0 else "blue")).add_to(harita)
    # Çizgiler ziyaret sırasını gösterir
    folium.PolyLine([[noktalar[i]["lat"], noktalar[i]["lng"]] for i in kapali]).add_to(harita)
    st_folium(harita, use_container_width=True, height=500, returned_objects=[])
    st.subheader("İterasyonlara göre en kısa mesafe")
    st.line_chart(pd.DataFrame({"km": gecmis}))

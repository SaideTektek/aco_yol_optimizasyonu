# Konya Yurt Yemek Dağıtımı - ACO Rota Optimizasyonu (Senaryo 1)
Yemek aracı Alaaddin Tepesi'nden (varsayılan çıkış noktası) çıkıp 20 yurda uğrar ve geri döner.

## Kurulum
1. `pip install -r requirements.txt`
2. Google Cloud'da Geocoding API ve Distance Matrix API'yi etkinleştirin.
3. `.streamlit/secrets.toml.example` dosyasını `secrets.toml` olarak kopyalayıp anahtarınızı yazın.
4. Adresler `data/noktalar.csv` dosyasındadır (ilk adres çıkış noktası).
5. `streamlit run app.py`

## Yöntem
Karınca j noktasını feromon^α × (1/mesafe)^β ile orantılı olasılıkla seçer. Her iterasyonda feromon buharlaşır, kısa turlar daha çok feromon bırakır.

## Mesafe türü
Google Maps yol (driving) mesafesi kullanılır.

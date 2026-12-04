"""Google Maps API: koordinat alma ve mesafe matrisi."""
import numpy as np
import googlemaps
import requests
from urllib.parse import quote

def geocode_v4(adres, anahtar):
    url = "https://geocode.googleapis.com/v4/geocode/address/" + quote(adres, safe="")
    veri = requests.get(url, headers={"X-Goog-Api-Key": anahtar},
                        params={"regionCode": "TR", "languageCode": "tr"}, timeout=20).json()
    if "error" in veri:
        raise ValueError(veri["error"]["message"])
    return [{"geometry": {"location": {"lat": s["location"]["latitude"],
                                       "lng": s["location"]["longitude"]}},
             "formatted_address": s.get("formattedAddress", "")}
            for s in veri.get("results", [])]

def koordinat_al(api_key, adresler):
    gmaps = googlemaps.Client(key=api_key)
    sonuc = []
    for adres in adresler:
        r = geocode_v4(adres, api_key)
        if not r:
            raise ValueError(f"Adres bulunamadı: {adres}")
        k = r[0]["geometry"]["location"]
        sonuc.append({"ad": adres, "lat": k["lat"], "lng": k["lng"],
                      "bulunan": r[0]["formatted_address"]})
    return sonuc


def surus_matrisi(api_key, noktalar):
    """Compute Routes ile yol mesafeleri (km). Alınanlar dosyada saklanır."""
    import json, os
    dosya = "mesafe_onbellek.json"
    onbellek = {}
    if os.path.exists(dosya):
        with open(dosya) as f:
            onbellek = json.load(f)

    def nokta(p):
        return {"location": {"latLng": {"latitude": p["lat"], "longitude": p["lng"]}}}

    D = np.zeros((len(noktalar), len(noktalar)))
    for i, a in enumerate(noktalar):
        for j, b in enumerate(noktalar):
            if i == j:
                continue
            ad = f'{a["lat"]},{a["lng"]}>{b["lat"]},{b["lng"]}'
            if ad not in onbellek:
                veri = requests.post(
                    "https://routes.googleapis.com/directions/v2:computeRoutes",
                    json={"origin": nokta(a), "destination": nokta(b), "travelMode": "DRIVE"},
                    headers={"X-Goog-Api-Key": api_key,
                             "X-Goog-FieldMask": "routes.distanceMeters"},
                    timeout=30).json()
                if not veri.get("routes"):
                    raise ValueError(veri.get("error", {}).get("message", "Rota bulunamadı"))
                onbellek[ad] = veri["routes"][0].get("distanceMeters", 0) / 1000
                with open(dosya, "w") as f:
                    json.dump(onbellek, f)
            D[i, j] = onbellek[ad]
    return D
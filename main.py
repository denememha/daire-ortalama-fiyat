#!/usr/bin/env python3
"""
Basit bir emlak fiyat hesaplayıcı.

Kullanıcıdan il, ilçe, mahalle ve opsiyonel olarak daire özelliklerini alır.
Bir CSV dosyasındaki (data.csv) verilerden ilgili filtrelemeyi yaparak
bu özelliklere sahip dairelerin ortalama fiyatını hesaplar ve sonucu ekrana yazdırır.

Veri seti olarak data.csv dosyası kullanılır. Bu dosya içerisinde sütunlar:
province, district, neighborhood, room_count, bathroom_count, area,
building_age, floor, price şeklindedir.
"""

import pandas as pd
from typing import Any, Dict


def type_cast(value: str) -> Any:
    """Veriyi uygun tipe dönüştürmeye çalışır.

    Her bir özellik kullanıcıdan metin olarak alınır. Eğer tamamı rakamlardan oluşuyorsa
    tam sayı, ondalık sayı içeriyorsa ondalıklı sayı, değilse olduğu gibi döner.
    """
    if value == "":
        return None
    # Rakam ve ondalık ayrımı için virgül veya nokta kullanılabilir
    cleaned = value.replace(",", ".").strip()
    # Eğer sadece rakamlardan oluşuyorsa integer döndür.
    if cleaned.replace(".", "", 1).isdigit():
        # Nokta varsa float, yoksa int
        return float(cleaned) if "." in cleaned else int(cleaned)
    return cleaned


def get_user_input() -> Dict[str, Any]:
    """Kullanıcıdan lokasyon ve daire özelliklerini toplar."""
    print("Daire bilgileri için lütfen aşağıdaki alanları doldurun (boş bırakabilirsiniz):")
    province = input("İl (province): ").strip()
    district = input("İlçe (district): ").strip()
    neighborhood = input("Mahalle (neighborhood): ").strip()
    room_count = input("Oda sayısı (room count, opsiyonel): ").strip()
    bathroom_count = input("Banyo sayısı (bathroom count, opsiyonel): ").strip()
    area = input("Alan (m², opsiyonel): ").strip()
    building_age = input("Bina yaşı (opsiyonel): ").strip()
    floor = input("Kat (floor, opsiyonel): ").strip()

    return {
        "province": province,
        "district": district,
        "neighborhood": neighborhood,
        "room_count": type_cast(room_count),
        "bathroom_count": type_cast(bathroom_count),
        "area": type_cast(area),
        "building_age": type_cast(building_age),
        "floor": type_cast(floor),
    }


def calculate_average_price(df: pd.DataFrame, criteria: Dict[str, Any]) -> float:
    """Belirtilen kriterlere göre ortalama fiyatı hesaplar.

    df: Veri çerçevesi
    criteria: Filtreleme için kullanılan parametreler

    Geriye bulunan kayıtların ortalama fiyatını döndürür. Kayıt bulunmazsa NaN döner.
    """
    # Lokasyon için zorunlu alanlar
    subset = df[
        (df["province"].str.lower() == criteria["province"].lower())
        & (df["district"].str.lower() == criteria["district"].lower())
        & (df["neighborhood"].str.lower() == criteria["neighborhood"].lower())
    ]
    # Opsiyonel özellikler
    optional_fields = ["room_count", "bathroom_count", "area", "building_age", "floor"]
    for field in optional_fields:
        value = criteria.get(field)
        if value is not None and value != "":
            # NaN olmayan kayıtların veri türüne göre karşılaştırma yapılır
            subset = subset[subset[field] == value]

    if subset.empty:
        return float("nan")
    return subset["price"].mean()


def main() -> None:
    """Programın giriş noktası."""
    try:
        df = pd.read_csv("data.csv")
    except FileNotFoundError:
        print("Veri dosyası (data.csv) bulunamadı. Lütfen aynı dizinde data.csv dosyasının olduğundan emin olun.")
        return

    criteria = get_user_input()
    # Zorunlu alanların boş olmaması gerekir
    if not criteria["province"] or not criteria["district"] or not criteria["neighborhood"]:
        print("İl, ilçe ve mahalle alanları zorunludur.")
        return

    avg_price = calculate_average_price(df, criteria)
    if pd.isna(avg_price):
        print("Belirtilen kriterlere göre sonuç bulunamadı.")
    else:
        print(f"Belirttiğiniz özelliklere sahip {criteria['province']}/{criteria['district']}/{criteria['neighborhood']} bölgesindeki dairelerin ortalama fiyatı: {avg_price:.2f} TL")


if __name__ == "__main__":
    main()
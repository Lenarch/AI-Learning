#!/usr/bin/env python3
# birleştir.py
# =====================================================
# türkçe_dataset.jsonl + kendi_verim.jsonl dosyalarını
# tek bir final_dataset.jsonl dosyasında birleştirir.
# Kendi verimiz 3x ağırlıkla eklenir (oversampling).
#
# Kullanım:
#   python birleştir.py

import json
import os
import random

BASE_PATH  = os.path.dirname(__file__)
FILE_BIG   = os.path.join(BASE_PATH, "türkçe_dataset.jsonl")
FILE_SMALL = os.path.join(BASE_PATH, "kendi_verim.jsonl")
OUTPUT     = os.path.join(BASE_PATH, "final_dataset.jsonl")

OVERSAMPLE = 3   # Kendi verimizi kaç kez tekrarla
SEED       = 42

print("=" * 55)
print("🔗  Dataset Birleştirici")
print("=" * 55)

def load_jsonl(path, label):
    if not os.path.exists(path):
        print(f"  ⚠️  {label} bulunamadı: {path}")
        return []
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    print(f"  📂 {label}: {len(records):,} örnek")
    return records

print("\n📂 Dosyalar yükleniyor...")
big   = load_jsonl(FILE_BIG,   "Alpaca-GPT4-TR (büyük)")
small = load_jsonl(FILE_SMALL, "Kendi verim")

if not big and not small:
    print("\n❌ Hiç dataset bulunamadı.")
    print("   Önce dataset_indir.py ve log_to_dataset.py çalıştırın.")
    exit(1)

# Kendi veriyi oversampling ile ağırlıklandır
oversampled_small = small * OVERSAMPLE
print(f"\n  ⚡ Kendi veri x{OVERSAMPLE} oversample: {len(oversampled_small):,} örnek")

# Birleştir ve karıştır
combined = big + oversampled_small
random.seed(SEED)
random.shuffle(combined)

# Kaydet
with open(OUTPUT, "w", encoding="utf-8") as f:
    for r in combined:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

file_size_mb = os.path.getsize(OUTPUT) / (1024 * 1024)

print("\n" + "=" * 55)
print(f"✅ Birleştirme tamamlandı!")
print(f"   📊 Alpaca-GPT4-TR  : {len(big):>10,}")
print(f"   📊 Kendi verim     : {len(small):>10,} (x{OVERSAMPLE} → {len(oversampled_small):,})")
print(f"   📊 Toplam final    : {len(combined):>10,}")
print(f"   💾 Dosya boyutu    : {file_size_mb:>9.1f} MB")
print(f"   📄 Çıktı           : {OUTPUT}")
print("=" * 55)
print("\n🚀 Bu dosyayı Google Colab'a yükleyerek fine-tuning başlatabilirsiniz!")
print("   Notebook: turkish_finetune_colab.py")

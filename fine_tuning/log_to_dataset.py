#!/usr/bin/env python3
# log_to_dataset.py
# =====================================================
# dil_egitim_log.md dosyasındaki soru-cevap çiftlerini
# fine-tuning için JSONL formatına dönüştürür.
#
# Kullanım:
#   python log_to_dataset.py

import re
import json
import os

LOG_PATH    = os.path.join(os.path.dirname(__file__), "..", "ai_writer", "dil_egitim_log.md")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "kendi_verim.jsonl")

print("=" * 55)
print("📋  Log → Dataset Dönüştürücü")
print(f"   {LOG_PATH}")
print(f"   → {OUTPUT_PATH}")
print("=" * 55)

with open(LOG_PATH, "r", encoding="utf-8") as f:
    text = f.read()

# Bölümleri ayır (## 1. Başlık, ## 2. Başlık ...)
blocks = re.split(r"\n## \d+\.", text)

records       = []
skipped_eng   = 0
skipped_empty = 0

SYSTEM_INSTRUCTION = "Sen yardımcı bir yapay zeka asistansın. Sorulara kısa, öz ve tamamen Türkçe yanıt ver."

for block in blocks[1:]:
    # Soruyu bul
    q_match = re.search(r">\s*(.+?)(?:\n|$)", block)
    # Yanıtı bul (LLaMA3: sonrası, --- öncesi)
    a_match = re.search(r"\*\*🤖 LLaMA3:\*\*\n([\s\S]+?)(?:\n---|\Z)", block)

    if not q_match or not a_match:
        skipped_empty += 1
        continue

    question = q_match.group(1).strip()
    answer   = a_match.group(1).strip()

    # Boş veya çok kısa yanıtları atla
    if len(answer) < 50:
        skipped_empty += 1
        continue

    # Türkçe karakter oranını hesapla
    # Türkçe'ye özgü karakterler: ğ, ş, ı, ö, ü, ç, İ, Ğ, Ş, Ö, Ü, Ç
    turkish_chars = set("ğşıöüçİĞŞÖÜÇ")
    tr_count = sum(1 for c in answer if c in turkish_chars)
    word_count = len(answer.split())

    # Türkçe yeterli değilse (İngilizce cevapsa) atla
    # Kriter: 100 kelimede en az 3 Türkçe özel karakter
    if word_count > 50 and tr_count < 3:
        skipped_eng += 1
        print(f"  ⏭️  Atlandı (İngilizce yanıt): {question[:50]}...")
        continue

    records.append({
        "instruction": SYSTEM_INSTRUCTION,
        "input":       question,
        "output":      answer,
    })

# Kaydet
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    for r in records:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

print("\n" + "=" * 55)
print(f"✅ Tamamlandı!")
print(f"   📊 Toplam blok        : {len(blocks)-1:>6}")
print(f"   ✅ Türkçe çift        : {len(records):>6}")
print(f"   🇬🇧 İngilizce (atlandı): {skipped_eng:>6}")
print(f"   ❌ Boş/kısa (atlandı) : {skipped_empty:>6}")
print(f"   📄 Çıktı              : {OUTPUT_PATH}")
print("=" * 55)

print("\n🔍 Kaydedilen örnekler:")
print("-" * 40)
for i, r in enumerate(records[:5]):
    print(f"\n[{i+1}] Soru: {r['input'][:60]}...")
    print(f"     Yanıt: {r['output'][:80]}...")

if len(records) > 0:
    print(f"\n🔗 Bu dosyayı türkçe_dataset.jsonl ile birleştirmek için:")
    print("   python birleştir.py")

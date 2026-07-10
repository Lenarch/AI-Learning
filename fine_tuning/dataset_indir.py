#!/usr/bin/env python3
# dataset_indir.py
# =====================================================
# malhajar/alpaca-gpt4-tr datsetini HuggingFace'den
# indirir ve fine-tune için JSONL formatına kaydeder.
#
# Kullanım:
#   pip install datasets
#   python dataset_indir.py

import json
import os
import sys

print("=" * 55)
print("🇹🇷  Türkçe Dataset İndirici")
print("   malhajar/alpaca-gpt4-tr → türkçe_dataset.jsonl")
print("=" * 55)

try:
    from datasets import load_dataset
except ImportError:
    print("\n❌ 'datasets' kütüphanesi bulunamadı.")
    print("   Kurmak için: pip install datasets")
    sys.exit(1)

# ─── İndir ───────────────────────────────────────────
print("\n📥 Dataset indiriliyor (52.000 örnek, ~50 MB)...")
try:
    ds = load_dataset("malhajar/alpaca-gpt4-tr", split="train")
except Exception as e:
    print(f"❌ İndirme hatası: {e}")
    print("   İnternet bağlantınızı ve HuggingFace erişiminizi kontrol edin.")
    sys.exit(1)

print(f"✅ {len(ds):,} örnek indirildi.")

# ─── JSONL'e kaydet ──────────────────────────────────
output_path = os.path.join(os.path.dirname(__file__), "türkçe_dataset.jsonl")
valid   = 0
skipped = 0

print(f"\n💾 '{output_path}' dosyasına kaydediliyor...")
with open(output_path, "w", encoding="utf-8") as f:
    for item in ds:
        instruction = (item.get("instruction") or "").strip()
        input_text  = (item.get("input")       or "").strip()
        output_text = (item.get("output")      or "").strip()

        # Boş veya çok kısa örnekleri atla
        if len(instruction) < 5 or len(output_text) < 10:
            skipped += 1
            continue

        row = {
            "instruction": instruction,
            "input":       input_text,
            "output":      output_text,
        }
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        valid += 1

# ─── Özet ────────────────────────────────────────────
file_size_mb = os.path.getsize(output_path) / (1024 * 1024)

print("\n" + "=" * 55)
print(f"✅ Tamamlandı!")
print(f"   📊 Toplam örnek : {len(ds):>10,}")
print(f"   ✅ Kaydedilen   : {valid:>10,}")
print(f"   ⏭️  Atlanan      : {skipped:>10,}")
print(f"   💾 Dosya boyutu : {file_size_mb:>9.1f} MB")
print(f"   📄 Çıktı dosyası: {output_path}")
print("=" * 55)

# Birkaç örneği önizle
print("\n🔍 İlk 3 örnek:")
print("-" * 40)
with open(output_path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        if i >= 3:
            break
        sample = json.loads(line)
        print(f"\n[Örnek {i+1}]")
        print(f"  Talimat : {sample['instruction'][:80]}...")
        print(f"  Yanıt   : {sample['output'][:80]}...")

print("\n🚀 Sonraki adım: Bu dosyayı Google Colab'a yükleyin.")
print("   Colab notebook: turkish_finetune_colab.py")

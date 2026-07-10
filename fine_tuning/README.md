# 🇹🇷 LLaMA 3.1 Türkçe Fine-Tuning

## Klasör Yapısı

```
fine_tuning/
├── dataset_indir.py           ← 1. Adım: Türkçe dataset indir
├── log_to_dataset.py          ← 2. Adım: Kendi log'unuzu dataset'e çevir
├── birleştir.py               ← 3. Adım: İki dataset'i birleştir
├── turkish_finetune_colab.py  ← 4. Adım: Colab'a yükle ve eğit
├── Modelfile                  ← 5. Adım: Ollama'ya kaydet
├── requirements.txt           ← Python bağımlılıkları
│
├── türkçe_dataset.jsonl       ← (oluşturulacak) 52k örnek
├── kendi_verim.jsonl          ← (oluşturulacak) log'dan çıkarılan
├── final_dataset.jsonl        ← (oluşturulacak) birleştirilmiş
└── turk-llama31-Q4_K_M.gguf  ← (Colab'dan indirilecek)
```

---

## Adım Adım Kılavuz

### Adım 1 — Dataset İndir (Lokal)

```powershell
cd c:\Users\User\Desktop\ai\fine_tuning
pip install datasets
python dataset_indir.py
```

Çıktı: `türkçe_dataset.jsonl` (~55 MB, 52.000 örnek)

---

### Adım 2 — Kendi Log'unuzu Dataset'e Çevir (Lokal)

```powershell
python log_to_dataset.py
```

Çıktı: `kendi_verim.jsonl` (Türkçe soru-cevap çiftleri)

---

### Adım 3 — Dataset'leri Birleştir (Lokal)

```powershell
python birleştir.py
```

Çıktı: `final_dataset.jsonl` (birleştirilmiş, karıştırılmış)

---

### Adım 4 — Google Colab'da Fine-Tune

1. [Google Colab](https://colab.research.google.com) açın
2. **Runtime > Change runtime type > T4 GPU** seçin
3. `turkish_finetune_colab.py` dosyasını yükleyin  
   veya içeriği kopyalayıp her `# HÜCRE X` bölümünü ayrı hücreye yapıştırın
4. (Opsiyonel) `final_dataset.jsonl` dosyasını da yükleyin
5. Hücreleri sırayla çalıştırın
6. Eğitim ~45-60 dakika sürer
7. Son hücre `.gguf` dosyasını otomatik indirir (~4.5 GB)

---

### Adım 5 — Ollama'ya Kaydet

```powershell
# .gguf dosyasını bu klasöre koyun, sonra:
cd c:\Users\User\Desktop\ai\fine_tuning
ollama create turk-llama -f Modelfile

# Test et
ollama run turk-llama
```

---

### Adım 6 — Uygulamalarda Kullan

**Discord Bot:**
```
!model turk-llama
```

**AI Writer:**  
Model listesinden `turk-llama` seçin (otomatik görünür)

---

## Beklenen Sonuç

| Özellik | llama3.1 (önce) | turk-llama (sonra) |
|---------|----------------|-------------------|
| Türkçe soru → Türkçe yanıt | ~%60 | ~%95+ |
| Teknik konuda Türkçe kalma | ~%40 | ~%85+ |
| Türkçe gramer kalitesi | Orta | İyi |
| Yanıt süresi | Aynı | Aynı |
| Model boyutu | 4.7 GB | ~4.5 GB |

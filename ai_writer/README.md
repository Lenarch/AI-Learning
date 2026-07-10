# AI Yazar — Kurulum ve Kullanım Rehberi

## Gereksinimler

| Gereksinim | Açıklama |
|---|---|
| Python 3.10+ | [python.org](https://python.org) |
| Ollama | [ollama.com](https://ollama.com) — yerel AI motoru |
| En az 1 model | `llama3`, `mistral`, `codellama` vb. |

---

## Kurulum (İlk Kez)

### 1. Ollama'yı kur ve bir model indir

```bash
# Windows: https://ollama.com/download adresinden indirin

# Model indir (birini seçin)
ollama pull llama3          # Genel amaçlı — önerilir
ollama pull mistral         # Hızlı ve hafif
ollama pull codellama       # Kod odaklı
ollama pull phi3            # Küçük ama yetenekli
```

### 2. Python bağımlılıklarını yükle

```bash
cd ai_writer
pip install -r requirements.txt
```

### 3. Uygulamayı başlat

```bash
# Önce Ollama'yı başlatın (ayrı terminal)
ollama serve

# Sonra uygulamayı başlatın
streamlit run app.py
```

Tarayıcınızda `http://localhost:8501` adresi otomatik açılır.

---

## Özellikler

### ✍️ Yazı Asistanı
Blog yazısı, makale, hikaye, şiir, e-posta, sosyal medya ve SEO içeriği üretir.
Sol panelden yazı türünü seçin, ardından ne istediğinizi yazın.

### 🔍 Kod Analizi
Bir kod problemi veya çözümü paylaşın. Uygulama:
- Problemin kök nedenini analiz eder
- Çözümün etkinliğini değerlendirir
- Alternatif yaklaşımlar önerir
- Performans ve güvenlik açısından değerlendirme yapar
- "Öğrenilen dersler" özetler

### 💡 Yazılım Danışmanı
"Web backend geliştirmek istiyorum" veya "makine öğrenmesi öğrenmek istiyorum" gibi bir hedef belirtin. Uygulama:
- Alana en uygun dili/framework'ü önerir ve nedenini açıklar
- Alternatiflerle karşılaştırma tablosu sunar
- Öğrenme yolu (roadmap) çizer
- İş piyasası bilgisi verir

---

## Klavye Kısayolları

| Eylem | Kısayol |
|---|---|
| Mesaj gönder | `Enter` |
| Yeni satır | `Shift + Enter` |

---

## Dışa Aktarma

Konuşmalar **TXT** veya **PDF** olarak indirilebilir (sol panel → Dışa Aktar).

---

## Sorun Giderme

**"Ollama Bağlı Değil" hatası:**
```bash
ollama serve   # Terminalde bu komutu çalıştırın
```

**"Model bulunamadı" hatası:**
```bash
ollama pull llama3   # Bir model indirin
```

**PDF Türkçe karakter sorunu:**
Türkçe karakterler PDF'te Latin harflerine dönüştürülür (fpdf2 sınırlaması). TXT formatı tam Türkçe destek sunar.

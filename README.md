# 🤖 AI-Learning

AI-Learning, yerel ve açık kaynaklı yapay zeka modelleriyle (özellikle Ollama kullanarak) etkileşime geçmek, özel verilerle modelleri eğitmek (fine-tuning) ve yapay zeka destekli metin üretimi yapmak için geliştirilmiş kapsamlı bir araç setidir.

Bu proje iki ana modülden oluşmaktadır:
1. **AI Writer:** Yerel modellerle metin üretimi ve sohbet yönetimi.
2. **Fine-Tuning:** Özel veri setleri oluşturma ve modelleri Türkçe (veya spesifik alanlarda) eğitme işlemleri.

---

## 📂 Proje Yapısı

### 1. `ai_writer/` (Yapay Zeka Yazarı & Asistanı)
Yerel ağınızda veya bilgisayarınızda çalışan Ollama modellerini kullanarak gelişmiş metinler üreten bir Python uygulaması.
* **`app.py` / `sohbet.py`:** Ana sohbet ve etkileşim arayüzü.
* **`ollama_client.py`:** Ollama API'si ile haberleşmeyi sağlayan köprü.
* **`prompts.py`:** Modele verilecek sistem promptlarının ve davranış kurallarının tutulduğu dosya.
* **`database.py`:** Sohbet geçmişini SQLite üzerinde tutarak bağlam (context) hafızasını korur.
* **`exporters.py`:** Üretilen metinleri dışa aktarmak (örneğin dosya olarak kaydetmek) için kullanılır.

### 2. `fine_tuning/` (Model İnce Ayar Araçları)
Modelleri kendi kullanım senaryonuza veya Türkçe diline daha iyi adapte edebilmeniz için veri seti hazırlama ve eğitim (Colab) araçları.
* **`dataset_indir.py` / `log_to_dataset.py`:** Uygulama loglarından veya dış kaynaklardan ham verileri çekip eğitim formatına dönüştürür.
* **`birleştir.py`:** Parçalı veri setlerini tek bir eğitim dosyası haline getirir.
* **`turkish_finetune_colab.py`:** Google Colab (veya benzeri GPU sunucuları) üzerinde modelin Türkçe yeteneklerini geliştirmek için kullanılan eğitim (fine-tuning) betiği.
* **`Modelfile`:** Eğitilmiş modeli Ollama sistemine entegre etmek için gerekli konfigürasyon dosyası.

---

## 🚀 Kurulum ve Kullanım

### Gereksinimler
* [Ollama](https://ollama.com/) (Yerel modelleri çalıştırmak için)
* Python 3.8+

### Adımlar

**1. Projeyi Klonlayın:**
```bash
git clone https://github.com/Lenarch/AI-Learning.git
cd AI-Learning
```
---
**2. Gerekli Kütüphaneleri Yükleyin: Her klasörün içindeki bağımlılıkları yüklemek için:**

```bash
# AI Writer için
cd ai_writer
pip install -r requirements.txt
# Fine-tuning işlemleri için
cd ../fine_tuning
pip install -r requirements.txt
```
---
**3. Ollama Modelini İndirin ve Başlatın: ai_writer modülünü kullanmadan önce Ollama'da bir modelin (örneğin Llama 3) kurulu olduğundan emin olun:**

```bash
ollama run llama3
```
---
**4. Uygulamayı Başlatın:**
```bash
cd ai_writer
python app.py
```

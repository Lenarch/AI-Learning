# turkish_finetune_colab.py
# =====================================================
# Google Colab'da çalıştırılacak LLaMA 3.1 Türkçe
# Fine-Tuning Notebook'u (Unsloth + QLoRA)
#
# KULLANIM:
#   1. Bu dosyayı Google Colab'a yükleyin (File > Upload)
#   2. Runtime > Change runtime type > T4 GPU seçin
#   3. Hücreleri sırayla çalıştırın (Runtime > Run All)
#   4. Eğitim ~45-60 dakika sürer
#   5. Sonunda .gguf dosyası indirilecek
# =====================================================

# ════════════════════════════════════════════════════
# HÜCRE 1 — Kurulum
# ════════════════════════════════════════════════════

# Unsloth ve gerekli kütüphaneler
# (Colab'da bu komutu çalıştırın)
"""
%%capture
!pip install unsloth
!pip install -q datasets trl transformers accelerate peft
"""

# ════════════════════════════════════════════════════
# HÜCRE 2 — GPU Kontrolü
# ════════════════════════════════════════════════════
import torch

print(f"CUDA kullanılabilir: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    vram_gb  = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"GPU: {gpu_name}")
    print(f"VRAM: {vram_gb:.1f} GB")
else:
    print("⚠️  GPU bulunamadı! Runtime > Change runtime type > T4 GPU seçin.")

# ════════════════════════════════════════════════════
# HÜCRE 3 — Model Yükle
# ════════════════════════════════════════════════════
from unsloth import FastLanguageModel

MAX_SEQ_LENGTH = 2048   # Maksimum token uzunluğu
DTYPE          = None   # Otomatik tespit (bf16/fp16)
LOAD_IN_4BIT   = True   # QLoRA için 4-bit quantization

print("📥 LLaMA 3.1 8B Instruct yükleniyor...")
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name     = "unsloth/Meta-Llama-3.1-8B-Instruct",
    max_seq_length = MAX_SEQ_LENGTH,
    dtype          = DTYPE,
    load_in_4bit   = LOAD_IN_4BIT,
)
print("✅ Model yüklendi!")

# ════════════════════════════════════════════════════
# HÜCRE 4 — LoRA Adaptörü Ekle
# ════════════════════════════════════════════════════
model = FastLanguageModel.get_peft_model(
    model,
    r                        = 16,    # LoRA rank (16-64 arası)
    target_modules           = [
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj",
    ],
    lora_alpha               = 16,
    lora_dropout             = 0,
    bias                     = "none",
    use_gradient_checkpointing = "unsloth",  # VRAM tasarrufu
    random_state             = 42,
)
print("✅ LoRA adaptörü eklendi!")
model.print_trainable_parameters()

# ════════════════════════════════════════════════════
# HÜCRE 5 — Dataset Yükle
# ════════════════════════════════════════════════════
from datasets import load_dataset, Dataset
import json

# Seçenek A: HuggingFace'den direkt indir (internet gerekli)
print("📥 Türkçe dataset indiriliyor...")
dataset = load_dataset("malhajar/alpaca-gpt4-tr", split="train")

# Seçenek B: Yüklediğiniz JSONL dosyasından (final_dataset.jsonl)
# Eğer kendi birleştirilmiş dataset'inizi kullanmak isterseniz:
# data = []
# with open("final_dataset.jsonl", "r", encoding="utf-8") as f:
#     for line in f:
#         data.append(json.loads(line))
# dataset = Dataset.from_list(data)

print(f"✅ {len(dataset):,} eğitim örneği hazır.")

# ════════════════════════════════════════════════════
# HÜCRE 6 — Prompt Şablonu
# ════════════════════════════════════════════════════

# Alpaca formatı — Türkçe
ALPACA_PROMPT = """Aşağıda bir görevi açıklayan talimat bulunmaktadır. Uygun ve Türkçe bir yanıt yazın.

### Talimat:
{}

### Giriş:
{}

### Yanıt:
{}"""

EOS_TOKEN = tokenizer.eos_token

def formatting_prompts_func(examples):
    instructions = examples["instruction"]
    inputs       = examples["input"]
    outputs      = examples["output"]
    texts        = []
    for inst, inp, out in zip(instructions, inputs, outputs):
        text = ALPACA_PROMPT.format(
            inst,
            inp if inp else "",
            out,
        ) + EOS_TOKEN
        texts.append(text)
    return {"text": texts}

dataset = dataset.map(formatting_prompts_func, batched=True)
print("✅ Prompt formatlaması tamamlandı.")

# ════════════════════════════════════════════════════
# HÜCRE 7 — Eğitim Parametreleri ve Başlatma
# ════════════════════════════════════════════════════
from trl import SFTTrainer
from transformers import TrainingArguments
from unsloth import is_bfloat16_supported

print("🚀 Eğitim başlıyor...")
print(f"   Toplam örnek: {len(dataset):,}")
print(f"   T4 GPU'da süre tahmini: ~45-60 dakika")

trainer = SFTTrainer(
    model              = model,
    tokenizer          = tokenizer,
    train_dataset      = dataset,
    dataset_text_field = "text",
    max_seq_length     = MAX_SEQ_LENGTH,
    dataset_num_proc   = 2,
    args = TrainingArguments(
        per_device_train_batch_size   = 2,
        gradient_accumulation_steps   = 4,    # Efektif batch size = 8
        warmup_steps                  = 20,
        num_train_epochs              = 3,    # 3 epoch → Türkçe kalıcı öğrenme
        learning_rate                 = 2e-4,
        fp16                          = not is_bfloat16_supported(),
        bf16                          = is_bfloat16_supported(),
        logging_steps                 = 50,
        optim                         = "adamw_8bit",
        weight_decay                  = 0.01,
        lr_scheduler_type             = "linear",
        seed                          = 42,
        output_dir                    = "outputs",
        report_to                     = "none",  # W&B kapalı
    ),
)

# Eğitimi başlat
trainer_stats = trainer.train()

print("\n✅ Eğitim tamamlandı!")
print(f"   Süre: {trainer_stats.metrics['train_runtime']:.0f} saniye")
print(f"   Son loss: {trainer_stats.metrics['train_loss']:.4f}")

# ════════════════════════════════════════════════════
# HÜCRE 8 — Modeli Kaydet (GGUF — Ollama formatı)
# ════════════════════════════════════════════════════

# Ollama'nın anlayacağı GGUF formatında kaydet
# q4_k_m → 4-bit quantization, iyi kalite/boyut dengesi
print("💾 Model GGUF formatında kaydediliyor...")
print("   (Bu işlem 10-15 dakika sürebilir)")

model.save_pretrained_gguf(
    "turk-llama31",       # Çıktı klasörü adı
    tokenizer,
    quantization_method = "q4_k_m",  # ~4.5 GB
)

print("✅ GGUF kaydı tamamlandı!")

# ════════════════════════════════════════════════════
# HÜCRE 9 — Dosyayı İndir
# ════════════════════════════════════════════════════
import os
from google.colab import files

# GGUF dosyasını bul
gguf_files = [f for f in os.listdir("turk-llama31") if f.endswith(".gguf")]
print(f"📦 GGUF dosyaları: {gguf_files}")

for gf in gguf_files:
    path = f"turk-llama31/{gf}"
    size_gb = os.path.getsize(path) / 1024**3
    print(f"\n⬇️  İndiriliyor: {gf} ({size_gb:.1f} GB)")
    files.download(path)

# ════════════════════════════════════════════════════
# HÜCRE 10 — Test Et (İndirmeden önce)
# ════════════════════════════════════════════════════
FastLanguageModel.for_inference(model)

test_prompt = ALPACA_PROMPT.format(
    "Python'da bir listeyi tersine çevirmenin en iyi yolu nedir?",
    "",
    "",
)

inputs = tokenizer([test_prompt], return_tensors="pt").to("cuda")

print("🧪 Test ediliyor...\n")
outputs = model.generate(
    **inputs,
    max_new_tokens = 200,
    temperature    = 0.5,
    top_p          = 0.9,
    do_sample      = True,
)
result = tokenizer.decode(outputs[0], skip_special_tokens=True)
# Sadece yanıt kısmını al
response = result.split("### Yanıt:")[-1].strip()
print(f"📝 Model yanıtı:\n{response}")

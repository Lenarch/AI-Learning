import urllib.request
import json

def chat(prompt, system="Sen yardımcı bir yapay zeka asistanısın. Türkçe yanıt ver."):
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt}
    ]
    payload = json.dumps({
        "model": "llama3:latest",
        "messages": messages,
        "stream": False
    }).encode("utf-8")

    req = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["message"]["content"]

# Test 1: Genel sohbet
print("=" * 60)
print("TEST 1: Genel sohbet")
print("=" * 60)
r1 = chat("Merhaba! Kendini tanıtır mısın?")
print(r1)

# Test 2: Yazı modu
print("\n" + "=" * 60)
print("TEST 2: Blog yazısı üretimi")
print("=" * 60)
r2 = chat("Python programlama dili hakkında kısa bir blog yazısı giriş paragrafı yaz.", 
          "Sen profesyonel bir içerik yazarısın. Markdown formatında yaz.")
print(r2)

# Test 3: Kod analizi
print("\n" + "=" * 60)
print("TEST 3: Kod analizi")
print("=" * 60)
r3 = chat(
    """Şu Python kodunda bir hata vardı: 
    my_list = [1, 2, 3]
    print(my_list[5])  # IndexError: list index out of range
    
    Çözüm: if len(my_list) > 5: print(my_list[5]) else: print('Index yok')
    
    Bu çözümü kısaca analiz et.""",
    "Sen bir kod analiz uzmanısın."
)
print(r3)

print("\n" + "=" * 60)
print("✅ Tüm testler tamamlandı!")
print("=" * 60)

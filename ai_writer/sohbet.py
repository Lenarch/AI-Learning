"""
llama3 ile Programlama Dilleri Derinlemesine Sohbet & Eğitim
Her dili öğret, yanlış bilgileri düzelt, karşılaştır.
"""

import urllib.request
import json
import time
from datetime import datetime

LOG_FILE = "dil_egitim_log.md"
BASE_URL = "http://localhost:11434/api/chat"
MODEL    = "llama3:latest"

class C:
    SORU   = "\033[96m"
    YANIT  = "\033[92m"
    DUZ    = "\033[93m"
    BASLIK = "\033[95m"
    BILGI  = "\033[94m"
    RESET  = "\033[0m"
    BOLD   = "\033[1m"

conversation_history = []
log_entries = []
duzeltme_sayac = 0

# ── Doğru Bilgi Bankası (düzeltme referansları) ──────────────
DOGRU_BILGILER = {
    "python_yil": ("1991", "Python, Guido van Rossum tarafından 1991 yılında yayımlandı."),
    "js_yil": ("1995", "JavaScript, Brendan Eich tarafından 1995 yılında sadece 10 günde tasarlandı."),
    "rust_yil": ("2015", "Rust'ın ilk kararlı sürümü (1.0) Mayıs 2015'te yayımlandı. Mozilla tarafından geliştirildi."),
    "go_yil": ("2009", "Go (Golang), Google tarafından 2009 yılında duyuruldu; 2012'de 1.0 çıktı."),
    "java_yil": ("1995", "Java, Sun Microsystems'ta James Gosling tarafından 1995 yılında geliştirildi."),
    "kotlin_yil": ("2016", "Kotlin'in 1.0 sürümü 2016'da JetBrains tarafından yayımlandı; Google 2017'de resmi Android dili ilan etti."),
    "swift_yil": ("2014", "Swift, Apple tarafından 2014 WWDC'de duyuruldu ve 2015'te açık kaynak yapıldı."),
    "rust_memory": ("sahiplik sistemi", "Rust'ta bellek güvenliği çöp toplayıcı (GC) olmadan ownership (sahiplik) sistemi ile sağlanır."),
    "ts_superset": ("üst küme", "TypeScript, JavaScript'in üst kümesidir (superset). Her geçerli JS kodu aynı zamanda geçerli TS kodudur."),
    "go_goroutine": ("goroutine", "Go'da concurrency goroutine ve channel ile sağlanır; thread'lerden çok daha hafiftir (~2KB başlangıç stack)."),
    "cpp_creator": ("Bjarne Stroustrup", "C++, Bjarne Stroustrup tarafından 1983'te Bell Labs'da geliştirildi."),
    "python_gil": ("GIL", "Python'un CPython implementasyonunda GIL (Global Interpreter Lock) aynı anda yalnızca bir thread'in çalışmasına izin verir."),
    "java_jvm": ("JVM", "Java'nın 'Write Once, Run Anywhere' özelliği JVM (Java Virtual Machine) sayesinde çalışır."),
}

def ollama_chat(user_msg: str, system: str = None, fresh: bool = False) -> str:
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    if not fresh:
        msgs += conversation_history[-10:]  # Son 10 mesajı bağlam olarak tut
    msgs.append({"role": "user", "content": user_msg})

    payload = json.dumps({
        "model": MODEL,
        "messages": msgs,
        "stream": False,
        "options": {"temperature": 0.6, "num_predict": 1500}
    }).encode("utf-8")

    req = urllib.request.Request(
        BASE_URL, data=payload,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            reply = data["message"]["content"]
            conversation_history.append({"role": "user",      "content": user_msg})
            conversation_history.append({"role": "assistant", "content": reply})
            return reply
    except Exception as e:
        return f"[HATA: {e}]"

def baslik(title: str):
    print(f"\n{C.BOLD}{C.BASLIK}{'═'*65}{C.RESET}")
    print(f"{C.BOLD}{C.BASLIK}  {title}{C.RESET}")
    print(f"{C.BOLD}{C.BASLIK}{'═'*65}{C.RESET}\n")

def ogret(bilgi: str):
    """Modele doğrudan bir bilgi öğret."""
    msg = f"Bu bilgiyi hafızana al ve ileriki yanıtlarında kullan: {bilgi}"
    print(f"{C.BILGI}📚 ÖĞRETİLEN BİLGİ → {bilgi[:100]}...{C.RESET}")
    ollama_chat(msg)

def sor(soru: str, sistem: str = None) -> str:
    print(f"{C.SORU}❓ SORU  → {soru}{C.RESET}")
    y = ollama_chat(soru, sistem)
    print(f"{C.YANIT}🤖 LLAMA3 →\n{y}{C.RESET}\n")
    return y

def duzelt(yanlis_ozet: str, dogru_bilgi: str) -> str:
    global duzeltme_sayac
    duzeltme_sayac += 1
    msg = (f"⚠️ Düzeltme #{duzeltme_sayac}: Şöyle dedin: '{yanlis_ozet}'. "
           f"Bu yanlış veya eksik. Doğrusu: {dogru_bilgi} "
           f"Bu bilgiyi kabul et ve 'Anladım, düzelttim:' diyerek özetle.")
    print(f"{C.DUZ}⚠️  DÜZELTME #{duzeltme_sayac} → {dogru_bilgi[:90]}...{C.RESET}")
    y = ollama_chat(msg)
    print(f"{C.YANIT}🤖 DÜZELTME SONRASI →\n{y}{C.RESET}\n")
    return y

def log(baslik_str, soru, yanit, duz=None):
    log_entries.append({
        "baslik": baslik_str, "soru": soru,
        "yanit": yanit,       "duzeltme": duz,
        "zaman": datetime.now().strftime("%H:%M:%S")
    })

def kaydet():
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("# 🧠 Programlama Dilleri — Derinlemesine Eğitim Sohbeti\n\n")
        f.write(f"**Model:** {MODEL} | **Tarih:** {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n")
        f.write(f"**Toplam Soru:** {len(log_entries)} | **Düzeltme:** {duzeltme_sayac}\n\n---\n\n")
        for i, e in enumerate(log_entries, 1):
            f.write(f"## {i}. {e['baslik']}\n*{e['zaman']}*\n\n")
            f.write(f"**❓ Soru:**\n> {e['soru']}\n\n")
            f.write(f"**🤖 LLaMA3:**\n{e['yanit']}\n\n")
            if e.get("duzeltme"):
                f.write(f"**⚠️ Düzeltme:**\n> {e['duzeltme']}\n\n")
            f.write("---\n\n")

SISTEM_GENEL = """Sen bir programlama dilleri uzmanısın.
Sorulara Türkçe, teknik, kapsamlı ve doğru yanıt ver.
Yıl bilgileri, yaratıcı isimleri ve teknik özellikler konusunda dikkatli ol.
Bilmediğin bir şey varsa bunu belirt."""

# ══════════════════════════════════════════════════════════════
#  PYTHON
# ══════════════════════════════════════════════════════════════
baslik("PYTHON — Tarih, Özellikler, Kullanım Alanları")
ogret("Python 1991 yılında Guido van Rossum tarafından yayımlandı. GIL (Global Interpreter Lock) nedeniyle CPU-bound çok-thread işlemlerinde yavaştır. Python 3.13+ ile GIL opsiyonel hale getirildi.")

y = sor("Python'un tarihini anlat: ne zaman, kim tarafından ve hangi amaçla geliştirildi?", SISTEM_GENEL)
log("Python — Tarih", "Python'un tarihi", y)

if "1991" not in y and "van rossum" not in y.lower():
    dy = duzelt("Python'un yılını/yaratıcısını yanlış verdin", DOGRU_BILGILER["python_yil"][1])
    log("Python Tarih Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Python'un güçlü olduğu 5 alan nedir? Her alan için somut kütüphane örnekleri ver.")
log("Python — Güçlü Alanlar", "Python'un güçlü alanları", y)
time.sleep(1)

y = sor("Python'da GIL nedir, ne gibi problemlere yol açar ve nasıl aşılabilir? "
        "Python 3.13'teki değişikliği de açıkla.")
log("Python — GIL", "GIL mekanizması ve çözümleri", y)
if "gil" not in y.lower():
    dy = duzelt("GIL'den hiç bahsetmedin", DOGRU_BILGILER["python_gil"][1])
    log("Python GIL Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Python'da tip sistemi nasıl çalışır? Type hints, mypy ve Pydantic'i açıkla.")
log("Python — Tip Sistemi", "Python type hints", y)
time.sleep(1)

y = sor("Python vs R: veri bilimi için hangisi ne zaman tercih edilmeli?")
log("Python vs R", "Veri bilimi dil karşılaştırması", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  JAVASCRIPT & TYPESCRIPT
# ══════════════════════════════════════════════════════════════
baslik("JAVASCRIPT & TYPESCRIPT")
ogret("JavaScript, Brendan Eich tarafından 1995'te sadece 10 günde tasarlandı. TypeScript, Microsoft tarafından 2012'de duyuruldu ve JavaScript'in strict superset'idir.")

y = sor("JavaScript'in tarihini ve neden 'sadece 10 günde tasarlandı' dendiğini açıkla.", SISTEM_GENEL)
log("JavaScript — Tarih", "JavaScript tarihi", y)
if "1995" not in y and "eich" not in y.lower():
    dy = duzelt("JS tarihini/yaratıcısını yanlış verdin", DOGRU_BILGILER["js_yil"][1])
    log("JS Tarih Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("JavaScript'in 'event loop' ve 'asynchronous' çalışma modeli nasıl işler? "
        "Promise, async/await ve callback'i karşılaştır.")
log("JavaScript — Event Loop", "JS asenkron model", y)
time.sleep(1)

y = sor("TypeScript neden ortaya çıktı? JavaScript'ten ne farkı var? "
        "TypeScript'in 'superset' olması ne anlama gelir?")
log("TypeScript — Tanım", "TypeScript vs JavaScript", y)
if "superset" not in y.lower() and "üst küme" not in y.lower():
    dy = duzelt("TypeScript'in superset özelliğini açıklamadın", DOGRU_BILGILER["ts_superset"][1])
    log("TS Superset Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Node.js nedir? Frontend'de kullanılan JavaScript ile backend JavaScript arasındaki "
        "teknik farkları açıkla. Deno ve Bun'u da karşılaştır.")
log("Node.js vs Deno vs Bun", "JS runtime karşılaştırması", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  RUST
# ══════════════════════════════════════════════════════════════
baslik("RUST — Sistem Programlama & Bellek Güvenliği")
ogret("Rust, Mozilla tarafından Graydon Hoare öncülüğünde geliştirildi. İlk kararlı sürüm (1.0) Mayıs 2015'te çıktı. Ownership sistemi ile GC olmadan bellek güvenliği sağlar. Stack Overflow'da 9 yıl üst üste 'en sevilen dil' seçildi.")

y = sor("Rust dilini tanıt: ne zaman, kim tarafından geliştirildi ve hangi problemi çözmek için tasarlandı?", SISTEM_GENEL)
log("Rust — Tarih & Amaç", "Rust'un tarihi", y)
if "mozilla" not in y.lower() or "2015" not in y:
    dy = duzelt("Rust'un yaratıcısı/yılı eksik/yanlış", DOGRU_BILGILER["rust_yil"][1])
    log("Rust Tarih Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Rust'un 'ownership' (sahiplik) sistemi nedir? "
        "Borrow checker nasıl çalışır? Neden çöp toplayıcı (garbage collector) kullanmaz?")
log("Rust — Ownership & Borrow Checker", "Rust bellek modeli", y)
if "ownership" not in y.lower() and "sahiplik" not in y.lower():
    dy = duzelt("Ownership sistemini açıklamadın", DOGRU_BILGILER["rust_memory"][1])
    log("Rust Ownership Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Rust'u C++ ile karşılaştır. Hangi senaryolarda Rust, hangilerinde C++ tercih edilmeli?")
log("Rust vs C++", "Sistem dili karşılaştırması", y)
time.sleep(1)

y = sor("Rust'un WebAssembly (WASM) ile ilişkisi nedir? "
        "Hangi büyük projeler Rust ile yazılmıştır? (Firefox, Discord, Cloudflare vb.)")
log("Rust — Kullanım Alanları", "Rust gerçek dünya kullanımı", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  GO (GOLANG)
# ══════════════════════════════════════════════════════════════
baslik("GO (GOLANG) — Google'ın Concurrency Dili")
ogret("Go, Google'da Robert Griesemer, Rob Pike ve Ken Thompson tarafından tasarlandı. 2009'da duyuruldu, 2012'de 1.0 çıktı. Goroutine'ler thread'lerden çok daha hafiftir (~2KB başlangıç stack). Kubernetes, Docker ve Terraform Go ile yazılmıştır.")

y = sor("Go dilini tanıt: kim geliştirdi, ne zaman çıktı ve hangi problemi çözmek için tasarlandı?", SISTEM_GENEL)
log("Go — Tarih", "Go'nun tarihi", y)
if "google" not in y.lower() or ("2009" not in y and "2012" not in y):
    dy = duzelt("Go'nun tarihini/yaratıcısını yanlış verdin", DOGRU_BILGILER["go_yil"][1])
    log("Go Tarih Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Go'da concurrency nasıl çalışır? Goroutine ve channel kavramlarını açıkla. "
        "Go'nun concurrency modelini Java'nın thread modeli ile karşılaştır.")
log("Go — Goroutine & Channel", "Go concurrency modeli", y)
if "goroutine" not in y.lower():
    dy = duzelt("Goroutine'den bahsetmedin", DOGRU_BILGILER["go_goroutine"][1])
    log("Go Goroutine Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Go'nun en büyük eleştirilen özelliği generics eksikliği idi. Go 1.18 ile gelen "
        "generics desteği ne gibi sorunları çözdü?")
log("Go — Generics", "Go 1.18 generics", y)
time.sleep(1)

y = sor("Hangi büyük açık kaynak projeler Go ile yazılmıştır? "
        "Go'nun microservices alanındaki gücü nereden geliyor?")
log("Go — Büyük Projeler", "Go gerçek dünya kullanımı", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  JAVA & KOTLIN
# ══════════════════════════════════════════════════════════════
baslik("JAVA & KOTLIN — JVM Ekosistemi")
ogret("Java, 1995'te Sun Microsystems'ta James Gosling tarafından geliştirildi. 'Write Once, Run Anywhere' JVM sayesinde mümkündür. Kotlin, JetBrains tarafından 2016'da (1.0) piyasaya sürüldü; Google 2017'de resmi Android dili ilan etti.")

y = sor("Java'nın 'Write Once, Run Anywhere' felsefesi JVM ile nasıl mümkün oldu? "
        "Java'nın tarihini ve günümüzdeki kullanım alanlarını açıkla.", SISTEM_GENEL)
log("Java — JVM & Tarih", "Java tarihi ve JVM", y)
if "jvm" not in y.lower() and "java virtual" not in y.lower():
    dy = duzelt("JVM'i açıklamadın", DOGRU_BILGILER["java_jvm"][1])
    log("Java JVM Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Kotlin neden ortaya çıktı? Java'nın hangi eksikliklerini gideriyor? "
        "Kotlin'in 'null safety' özelliğini açıkla.")
log("Kotlin — Null Safety", "Kotlin vs Java", y)
time.sleep(1)

y = sor("Java'da Spring Boot ile Kotlin'de Ktor'u karşılaştır. "
        "Modern backend geliştirme için hangisi daha iyi?")
log("Spring Boot vs Ktor", "JVM backend frameworkleri", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  C & C++
# ══════════════════════════════════════════════════════════════
baslik("C & C++ — Sistem Programlamanın Temelleri")
ogret("C, Dennis Ritchie tarafından Bell Labs'da 1972'de geliştirildi. C++, Bjarne Stroustrup tarafından 1983'te Bell Labs'da, C'ye nesne yönelimli özellikler ekleyerek geliştirildi.")

y = sor("C ve C++ arasındaki temel farklar nelerdir? C'nin hâlâ neden kullanıldığını açıkla.", SISTEM_GENEL)
log("C vs C++", "C ve C++ karşılaştırması", y)
if "stroustrup" not in y.lower() and "bjarne" not in y.lower():
    dy = duzelt("C++'ın yaratıcısını belirtmedin", DOGRU_BILGILER["cpp_creator"][1])
    log("C++ Yaratıcı Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("C++'da manuel bellek yönetimi nasıl çalışır? "
        "Modern C++ (C++11/14/17/20) ile gelen akıllı pointer'lar (unique_ptr, shared_ptr) nelerdir?")
log("C++ — Bellek Yönetimi", "C++ smart pointers", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  SWIFT & DART
# ══════════════════════════════════════════════════════════════
baslik("SWIFT & DART — Mobil Geliştirme Dilleri")
ogret("Swift, Apple tarafından 2014 WWDC'de duyuruldu. Dart, Google tarafından 2011'de geliştirildi; Flutter ile birlikte 2018'de popülerleşti.")

y = sor("Swift neden Objective-C'nin yerini aldı? Swift'in temel özelliklerini ve iOS/macOS ekosistemindeki rolünü anlat.", SISTEM_GENEL)
log("Swift — Tarih & Özellikler", "Swift dili", y)
if "2014" not in y and "apple" not in y.lower():
    dy = duzelt("Swift'in yılı/yaratıcısını atladın", DOGRU_BILGILER["swift_yil"][1])
    log("Swift Tarih Düzeltme", "—", dy, dy[:100])
time.sleep(1)

y = sor("Dart dili nedir? Flutter ile ilişkisi nedir? "
        "Flutter'ı React Native ve Xamarin ile karşılaştır.")
log("Dart & Flutter", "Dart ve cross-platform geliştirme", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  RUBY, PHP, R, JULIA
# ══════════════════════════════════════════════════════════════
baslik("RUBY, PHP, R, JULIA — Özel Amaçlı Diller")

y = sor("Ruby on Rails neden web geliştirmede devrim yarattı? "
        "Ruby'nin 'convention over configuration' felsefesi nedir?", SISTEM_GENEL)
log("Ruby & Rails", "Ruby on Rails felsefesi", y)
time.sleep(1)

y = sor("PHP hâlâ geçerli bir dil mi? WordPress'in web'in %43'ünü çalıştırması ne anlama geliyor? "
        "Modern PHP (8.x) eski PHP'den ne kadar farklı?")
log("PHP — Günümüzdeki Durumu", "PHP modern vs eski", y)
time.sleep(1)

y = sor("Julia dili neden veri bilimi ve bilimsel hesaplama için tasarlandı? "
        "Python ve R'dan ne farkı var? 'Two-language problem'ı nasıl çözüyor?")
log("Julia — Bilimsel Hesaplama", "Julia dili ve two-language problem", y)
time.sleep(2)

# ══════════════════════════════════════════════════════════════
#  GENEL KARŞILAŞTIRMA
# ══════════════════════════════════════════════════════════════
baslik("GENEL DİL KARŞILAŞTIRMASI & ÖZET")

y = sor("Şu 5 kriteri göz önünde bulundurarak dilleri karşılaştır: "
        "1) Öğrenme kolaylığı 2) Performans 3) İş imkânı 4) Topluluk büyüklüğü 5) Gelecek potansiyeli. "
        "Bir tablo formatında Python, JavaScript, Go, Rust, Java, Kotlin, Swift, C++ için değerlendirme yap.")
log("Genel Dil Karşılaştırma Tablosu", "5 kriter üzerinden karşılaştırma", y)
time.sleep(1)

y = sor("2025 itibarıyla en hızlı büyüyen programlama dilleri hangileri? "
        "Rust, Go ve TypeScript'in yükselişinin arkasındaki sebepler neler?")
log("Hızlı Büyüyen Diller 2025", "Trend olan diller", y)
time.sleep(1)

y = sor("Bir yazılım geliştiricisi olarak bu sohbette hangi diller hakkında en çok yeni bilgi öğrendin? "
        "Hangi dillerle ilgili bilgini pekiştirdin, hangileri hakkında eksiklerin olduğunu düşünüyorsun?")
log("Model Öz Değerlendirmesi", "Model kendi bilgisini değerlendiriyor", y)

# ══════════════════════════════════════════════════════════════
baslik("SOHBET TAMAMLANDI — KAYDEDİLİYOR")
kaydet()

print(f"\n{C.BOLD}📊 İSTATİSTİK:{C.RESET}")
print(f"   • Toplam soru    : {len(log_entries)}")
print(f"   • Düzeltme yapıldı : {duzeltme_sayac}")
print(f"   • Log dosyası    : {LOG_FILE}")
print(f"\n{C.BOLD}✅ Tüm sohbet '{LOG_FILE}' dosyasına kaydedildi!{C.RESET}\n")

# exporters.py
# TXT ve PDF dışa aktarma

import re
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------------------
# Yardımcı
# ---------------------------------------------------------------------------

def _strip_markdown(text: str) -> str:
    """Markdown işaretlerini temiz metne dönüştür (PDF için)."""
    text = re.sub(r"```[\s\S]*?```", lambda m: m.group(0), text)  # kod bloklarını koru
    text = re.sub(r"#{1,6}\s*(.+)", r"\1", text)       # başlıklar
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)        # kalın
    text = re.sub(r"\*(.+?)\*",     r"\1", text)        # italik
    text = re.sub(r"`(.+?)`",       r"\1", text)        # inline kod
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)     # linkler
    text = re.sub(r"^[-*+]\s+", "• ", text, flags=re.MULTILINE)  # listeler
    return text.strip()


def get_stats(text: str) -> dict:
    """Kelime/karakter istatistiklerini döndür."""
    words   = len(text.split()) if text.strip() else 0
    chars   = len(text)
    chars_ns = len(text.replace(" ", "").replace("\n", ""))
    reading  = max(1, round(words / 200))  # ~200 kelime/dakika
    return {
        "words":         words,
        "chars":         chars,
        "chars_no_space": chars_ns,
        "reading_min":   reading,
    }


# ---------------------------------------------------------------------------
# TXT
# ---------------------------------------------------------------------------

def export_txt(messages: list, title: str = "AI Yazar - Konuşma") -> bytes:
    """Konuşmayı UTF-8 metin dosyası olarak döndür."""
    lines = [
        title,
        f"Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
        "=" * 60,
        "",
    ]
    for msg in messages:
        role = "👤 Kullanıcı" if msg["role"] == "user" else "🤖 Asistan"
        lines += ["", f"[ {role} ]", "-" * 40, msg["content"], ""]

    return "\n".join(lines).encode("utf-8")


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------

def export_pdf(messages: list, title: str = "AI Yazar - Konuşma") -> bytes:
    """
    fpdf2 kullanarak PDF oluştur.
    Türkçe karakter desteği için Helvetica + latin-1 encode kullanılır.
    Kod blokları [KOD BLOĞU] etiketiyle korunur.
    """
    try:
        from fpdf import FPDF

        TR_MAP = str.maketrans(
            "şŞğĞıİöÖüÜçÇ",
            "sSgGiIoOuUcC",
        )

        def safe(s: str) -> str:
            return s.translate(TR_MAP)

        class PDF(FPDF):
            def header(self):
                self.set_font("Helvetica", "B", 15)
                self.set_text_color(108, 57, 220)
                self.cell(0, 10, safe(title), align="C", new_x="LMARGIN", new_y="NEXT")
                self.set_font("Helvetica", size=9)
                self.set_text_color(130, 130, 130)
                self.cell(
                    0, 6,
                    f"Tarih: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
                    align="C", new_x="LMARGIN", new_y="NEXT",
                )
                self.ln(4)
                self.set_draw_color(108, 57, 220)
                self.line(10, self.get_y(), 200, self.get_y())
                self.ln(4)

            def footer(self):
                self.set_y(-15)
                self.set_font("Helvetica", "I", 8)
                self.set_text_color(130, 130, 130)
                self.cell(0, 10, f"Sayfa {self.page_no()}", align="C")

        pdf = PDF()
        pdf.set_auto_page_break(auto=True, margin=18)
        pdf.add_page()

        for msg in messages:
            is_user = msg["role"] == "user"
            role_label = "Kullanici" if is_user else "Asistan"

            # Rol etiketi
            if is_user:
                pdf.set_fill_color(235, 228, 255)
                pdf.set_text_color(60, 20, 140)
            else:
                pdf.set_fill_color(220, 240, 255)
                pdf.set_text_color(10, 60, 140)

            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 7, f"  {role_label}:", fill=True, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)

            # İçerik
            raw   = msg["content"]
            # Kod bloklarını koru
            blocks = re.split(r"(```[\s\S]*?```)", raw)
            pdf.set_text_color(30, 30, 30)

            for block in blocks:
                if block.startswith("```"):
                    # Kod bloğu
                    code_lines = block.strip("`").strip().split("\n")
                    pdf.set_font("Courier", size=8)
                    pdf.set_fill_color(240, 240, 240)
                    for cl in code_lines:
                        pdf.set_font("Courier", size=8)
                        try:
                            pdf.multi_cell(0, 5, safe(cl), fill=True, new_x="LMARGIN", new_y="NEXT")
                        except Exception:
                            pdf.multi_cell(0, 5, "...", fill=True, new_x="LMARGIN", new_y="NEXT")
                    pdf.ln(2)
                else:
                    # Normal metin
                    clean = _strip_markdown(block)
                    if not clean:
                        continue
                    pdf.set_font("Helvetica", size=10)
                    try:
                        pdf.multi_cell(0, 6, safe(clean), new_x="LMARGIN", new_y="NEXT")
                    except Exception:
                        pdf.multi_cell(0, 6, "...", new_x="LMARGIN", new_y="NEXT")

            pdf.ln(4)
            # Ayırıcı çizgi
            pdf.set_draw_color(200, 200, 220)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(4)

        return bytes(pdf.output())

    except ImportError:
        # fpdf2 kurulu değilse TXT döndür
        return export_txt(messages, title)
    except Exception as exc:
        return f"PDF hatası: {exc}".encode("utf-8")

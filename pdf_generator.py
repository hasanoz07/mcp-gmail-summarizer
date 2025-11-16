import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def setup_turkish_font():
    """Türkçe karakter desteği için font ayarla"""
    try:
        # DejaVu Sans font'u kaydet (Türkçe karakterleri destekler)
        # Bu font çoğu sistemde varsayılan olarak gelir
        pdfmetrics.registerFont(TTFont('DejaVu', '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
        return 'DejaVu'
    except:
        try:
            # Alternatif: Helvetica (sınırlı Türkçe desteği)
            pdfmetrics.registerFont(TTFont('Turkish', '/System/Library/Fonts/Helvetica.ttc'))
            return 'Turkish'
        except:
            # Son çare: Varsayılan Helvetica (bazı karakterler eksik olabilir)
            return 'Helvetica'

def create_pdf_from_text(content, output_filename, title="Belge"):
    """
    Türkçe karakterli PDF oluşturucu
    
    Args:
        content: PDF içeriği
        output_filename: Dosya adı
        title: Başlık
    
    Returns:
        str: PDF dosya yolu
    """
    
    # Font ayarla
    turkish_font = setup_turkish_font()
    
    # Dosya adını düzenle
    if not output_filename.endswith('.pdf'):
        output_filename += '.pdf'
    
    # Çıktı klasörü
    output_dir = os.path.join(SCRIPT_DIR, 'generated_pdfs')
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, output_filename)
    
    # PDF oluştur
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    styles = getSampleStyleSheet()
    
    # Türkçe karakterler için özel stiller
    title_style = ParagraphStyle(
        'TurkishTitle',
        parent=styles['Title'],
        fontName=turkish_font,
        fontSize=18,
        spaceAfter=20
    )
    
    body_style = ParagraphStyle(
        'TurkishBody',
        parent=styles['BodyText'],
        fontName=turkish_font,
        fontSize=11,
        leading=16,
        spaceAfter=12
    )
    
    normal_style = ParagraphStyle(
        'TurkishNormal',
        parent=styles['Normal'],
        fontName=turkish_font,
        fontSize=10
    )
    
    story = []
    
    # Başlık
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 0.3 * inch))
    
    # Tarih
    date_str = datetime.now().strftime('%d.%m.%Y %H:%M')
    story.append(Paragraph(f"Tarih: {date_str}", normal_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # İçerik - paragraf paragraf
    for line in content.split('\n'):
        if line.strip():
            story.append(Paragraph(line.strip(), body_style))
            story.append(Spacer(1, 0.1 * inch))
    
    # Oluştur
    doc.build(story)
    
    print(f"✅ PDF oluşturuldu: {output_path}")
    return output_path


# Test
if __name__ == '__main__':
    test_content = """Bu bir test PDF'idir.

İçerik buraya yazılır. Türkçe karakterler: ğ ü ş ı ö ç Ğ Ü Ş İ Ö Ç

Birden fazla paragraf olabilir.

Ödev tamamlanmıştır."""
    
    pdf_path = create_pdf_from_text(test_content, "turkish_test.pdf", "Türkçe Test Belgesi")
    print(f"Test PDF: {pdf_path}")
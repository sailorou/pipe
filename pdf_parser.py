import fitz  # PyMuPDF
import re
import os
import tempfile
from PIL import Image
import pytesseract

WELD_NO_RE = re.compile(r"(Weld|焊口|W|JW|JW-?)\s*[:\-]?\s*([A-Za-z0-9\-\_]+)", re.I)


def extract_annotations_and_images(pdf_path, out_dir="data/extracted", use_ocr=True):
    """
    解析 PDF 注释/文字，提取可能的焊口号与截图。支持 Tesseract OCR（用于扫描件）。
    返回：list of dict: {page, text, welds, annots, text_images}
    """
    os.makedirs(out_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    results = []
    for pno in range(len(doc)):
        page = doc[pno]
        text = page.get_text("text") or ""
        welds = []
        for m in WELD_NO_RE.finditer(text):
            welds.append({
                "match": m.group(0),
                "weld_no": m.group(2),
                "page": pno + 1
            })

        annots = []
        try:
            aiter = page.annots()
        except Exception:
            aiter = None
        if aiter:
            for idx, annot in enumerate(aiter, start=1):
                try:
                    content = annot.info.get("content", "") if hasattr(annot, "info") else ""
                    rect = annot.rect
                    ann = {"type": str(annot.type) if hasattr(annot, "type") else "annot", "content": content, "rect": rect}
                    # 截图注释区域
                    try:
                        pix = page.get_pixmap(clip=rect, dpi=150)
                        img_path = os.path.join(out_dir, f"{os.path.basename(pdf_path)}_p{pno+1}_annot_{idx}.png")
                        pix.save(img_path)
                        ann["image_path"] = img_path
                    except Exception:
                        ann["image_path"] = None
                    annots.append(ann)
                except Exception:
                    continue

        text_images = []
        # 利用文本搜索定位并截图
        for hit in welds:
            try:
                rects = page.search_for(hit["weld_no"]) if hit.get("weld_no") else []
            except Exception:
                rects = []
            if rects:
                r = rects[0]
                try:
                    pix = page.get_pixmap(clip=r + (10, 10, 10, 10), dpi=150)
                    img_name = os.path.join(out_dir, f"{os.path.basename(pdf_path)}_p{pno+1}_weld_{hit['weld_no']}.png")
                    pix.save(img_name)
                    text_images.append({"weld_no": hit["weld_no"], "image_path": img_name, "rect": r})
                except Exception:
                    continue

        # 如果需要 OCR（处理扫描件），对整页或注释截图做 OCR
        ocr_text = ""
        if use_ocr:
            try:
                pix = page.get_pixmap(dpi=200)
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
                    pix.save(tf.name)
                    tf.flush()
                    img = Image.open(tf.name)
                    ocr_text = pytesseract.image_to_string(img, lang='chi_sim+eng')
                try:
                    os.unlink(tf.name)
                except Exception:
                    pass
            except Exception:
                ocr_text = ""
            # 从 OCR 文本再做正则匹配
            for m in WELD_NO_RE.finditer(ocr_text):
                welds.append({
                    "match": m.group(0),
                    "weld_no": m.group(2),
                    "page": pno + 1,
                    "ocr": True
                })

        results.append({
            "page": pno + 1,
            "text": text,
            "ocr_text": ocr_text,
            "welds": welds,
            "annots": annots,
            "text_images": text_images
        })
    doc.close()
    return results

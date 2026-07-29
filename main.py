import sys
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QMessageBox, QTableWidget, QTableWidgetItem, QLabel, QComboBox
)
from PySide6.QtCore import Qt
from importers import import_welds_from_csv, import_pipelines_from_excel
from db import Session
from models import Weld, Pipeline

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("管线焊口检测助手")
        self.resize(1100, 700)
        w = QWidget()
        layout = QVBoxLayout()

        top_row = QHBoxLayout()
        btn_import_pipeline = QPushButton("导入管线 (Excel)")
        btn_import_pipeline.clicked.connect(self.import_pipeline)
        btn_import_welds = QPushButton("导入焊口 (CSV)")
        btn_import_welds.clicked.connect(self.import_welds)
        btn_import_pdf = QPushButton("导入标注 PDF (解析焊口)")
        btn_import_pdf.clicked.connect(self.import_pdf)

        self.pipeline_combo = QComboBox()
        self.pipeline_combo.setEditable(False)
        self.pipeline_combo.setToolTip("选择当前工程管线（导入焊口时可指定）")
        top_row.addWidget(QLabel("当前管线:"))
        top_row.addWidget(self.pipeline_combo)
        top_row.addWidget(btn_import_pipeline)
        top_row.addWidget(btn_import_welds)
        top_row.addWidget(btn_import_pdf)
        top_row.addStretch()

        self.table = QTableWidget()
        layout.addLayout(top_row)
        layout.addWidget(self.table)
        w.setLayout(layout)
        self.setCentralWidget(w)
        self.load_pipelines()
        self.load_welds_table()

    def load_pipelines(self):
        session = Session()
        pls = session.query(Pipeline).all()
        self.pipeline_combo.clear()
        self.pipeline_combo.addItem("")
        for p in pls:
            self.pipeline_combo.addItem(p.name)
        session.close()

    def import_pipeline(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择管线 Excel 文件", "", "Excel Files (*.xlsx *.xls)")
        if path:
            count = import_pipelines_from_excel(path)
            QMessageBox.information(self, "导入完成", f"导入了 {count} 条管线（若存在则跳过）")
            self.load_pipelines()
            self.load_welds_table()

    def import_welds(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择焊口 CSV 文件", "", "CSV Files (*.csv)")
        if path:
            pipeline_name = self.pipeline_combo.currentText() or None
            res = import_welds_from_csv(path, pipeline_name=pipeline_name)
            QMessageBox.information(self, "导入完成", f"新增: {res['added']}, 重复: {len(res['duplicates'])}")
            self.load_welds_table()

    def import_pdf(self):
        from pdf_parser import extract_annotations_and_images
        path, _ = QFileDialog.getOpenFileName(self, "选择标注 PDF 文件", "", "PDF Files (*.pdf)")
        if not path:
            return
        out = QFileDialog.getExistingDirectory(self, "选择截图与解析输出目录", os.path.join(os.getcwd(), "data", "extracted"))
        if not out:
            out = os.path.join(os.getcwd(), "data", "extracted")
        results = extract_annotations_and_images(path, out_dir=out, use_ocr=True)
        # 简单展示解析到的焊口候选
        candidates = []
        for r in results:
            for w in r.get('welds', []):
                candidates.append(f"页{r['page']}: {w.get('weld_no')} (OCR:{w.get('ocr', False)})")
        QMessageBox.information(self, "PDF 解析完毕", f"找到候选焊口: \n" + "\n".join(candidates[:50]))

    def load_welds_table(self):
        session = Session()
        welds = session.query(Weld).all()
        self.table.setRowCount(len(welds))
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["焊口号", "类型", "寸径", "管线", "创建时间"])
        for i, w in enumerate(welds):
            self.table.setItem(i, 0, QTableWidgetItem(w.weld_no))
            self.table.setItem(i, 1, QTableWidgetItem(w.weld_type or ""))
            self.table.setItem(i, 2, QTableWidgetItem(str(w.diameter_inch or "")))
            self.table.setItem(i, 3, QTableWidgetItem(w.pipeline.name if w.pipeline else ""))
            self.table.setItem(i, 4, QTableWidgetItem(w.created_at.strftime('%Y-%m-%d %H:%M:%S')))
        session.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    mw = MainWindow()
    mw.show()
    sys.exit(app.exec())

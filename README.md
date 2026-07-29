# Pipe Inspector - 离线桌面应用 (PySide6)

本仓库提供一个离线的管线焊口检测管理工具的初始实现，特点：
- 前端：PySide6（中文界面）
- 存储：SQLite（SQLAlchemy ORM）
- PDF 解析：PyMuPDF + Tesseract OCR（用于扫描图纸）
- 导入：pandas 支持 CSV / Excel
- 报表：pandas -> Excel/CSV（可扩展为 PDF）

快速运行：
1. 建议创建虚拟环境并安装依赖：
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt

2. 安装 Tesseract（系统级）：
   - Windows: https://github.com/tesseract-ocr/tesseract/releases
   - 安装后请确保 tesseract.exe 在 PATH 中，或设置环境变量 TESSERACT_CMD 指向可执行文件。

3. 运行程序：
   python main.py

主要文件说明：
- models.py：SQLAlchemy 模型定义（Pipeline, Weld, TestRecord, RuleTemplate）
- db.py：数据库初始化与会话
- pdf_parser.py：PDF 注释与 OCR 提取示例（需根据实际图纸调整正则）
- importers.py：CSV/Excel 导入示例（含重复焊口校验）
- rule_engine.py：规则引擎示例（JSON 规则模板）
- main.py：简单的 PySide6 GUI
- reports.py：汇总与导出示例

下一步建议：
- 根据真实 PDF 样本调整 pdf_parser.py 的正则、截图与 OCR 参数。
- 实现检测录入（TestRecord）的 GUI 与 CRUD。
- 实现规则模板的管理界面（便于用户按工程自定义检测比例规则）。
- 添加完整的报表模板（合格率、已检测/待检测/完成统计、按寸径/分类汇总），并支持导出为 Excel/PDF。

如需我把更多功能直接提交到此分支（比如检测录入窗体、规则管理页、打包脚本），回复确认即可.

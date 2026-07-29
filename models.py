from sqlalchemy import (
    Column, Integer, String, DateTime, Float, ForeignKey, JSON
)
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()

class Pipeline(Base):
    __tablename__ = "pipelines"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)              # 管线号
    drawing_no = Column(String, nullable=True)         # 图纸号
    material = Column(String, nullable=True)
    pressure_class = Column(String, nullable=True)
    medium_system = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    welds = relationship("Weld", back_populates="pipeline", cascade="all,delete-orphan")

class Weld(Base):
    __tablename__ = "welds"
    id = Column(Integer, primary_key=True)
    weld_no = Column(String, nullable=False)           # 焊口号（应用层保证唯一）
    weld_type = Column(String, nullable=True)          # FW / SW / butt/fillet 等
    diameter_inch = Column(Float, nullable=True)       # 寸径
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"))
    drawing_page = Column(Integer, nullable=True)
    drawing_x = Column(Float, nullable=True)
    drawing_y = Column(Float, nullable=True)
    image_path = Column(String, nullable=True)         # 截图保存路径
    created_at = Column(DateTime, default=datetime.utcnow)

    pipeline = relationship("Pipeline", back_populates="welds")
    tests = relationship("TestRecord", back_populates="weld", cascade="all,delete-orphan")

class TestRecord(Base):
    __tablename__ = "test_records"
    id = Column(Integer, primary_key=True)
    weld_id = Column(Integer, ForeignKey("welds.id"))
    test_type = Column(String, nullable=False)         # RT/UT/PT/MT/Hardness/PMI/HT 等
    result = Column(String, nullable=True)             # 合格/不合格/待评定/数值等
    percent_examined = Column(Float, nullable=True)    # 如果部分抽检，记录��分比
    notes = Column(String, nullable=True)
    tested_at = Column(DateTime, default=datetime.utcnow)
    tested_by = Column(String, nullable=True)

    weld = relationship("Weld", back_populates="tests")

class RuleTemplate(Base):
    __tablename__ = "rule_templates"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    rule_json = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

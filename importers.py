import pandas as pd
from db import Session
from models import Pipeline, Weld


def import_pipelines_from_excel(file_path, sheet_name=0):
    df = pd.read_excel(file_path, sheet_name=sheet_name, dtype=str)
    session = Session()
    created = 0
    for _, row in df.iterrows():
        name = str(row.get("pipeline") or row.get("管线号") or row.get("name") or "").strip()
        if not name:
            continue
        pipeline = session.query(Pipeline).filter_by(name=name).first()
        if not pipeline:
            pipeline = Pipeline(
                name=name,
                drawing_no=row.get("drawing_no") or row.get("图纸号"),
                material=row.get("material"),
                pressure_class=row.get("pressure_class"),
                medium_system=row.get("medium_system")
            )
            session.add(pipeline)
            created += 1
    session.commit()
    session.close()
    return created


def import_welds_from_csv(file_path, pipeline_name=None):
    df = pd.read_csv(file_path, dtype=str)
    session = Session()
    pipeline = None
    if pipeline_name:
        pipeline = session.query(Pipeline).filter_by(name=pipeline_name).first()
        if not pipeline:
            pipeline = Pipeline(name=pipeline_name)
            session.add(pipeline)
            session.flush()
    added = 0
    duplicates = []
    for _, row in df.iterrows():
        weld_no = str(row.get("weld_no") or row.get("焊口号") or "").strip()
        if not weld_no:
            continue
        q = session.query(Weld).filter_by(weld_no=weld_no)
        if pipeline:
            q = q.filter_by(pipeline_id=pipeline.id)
        exists = q.first()
        if exists:
            duplicates.append(weld_no)
            continue
        w = Weld(
            weld_no=weld_no,
            weld_type=row.get("weld_type") or row.get("类型"),
            diameter_inch=float(row.get("diameter", 0)) if row.get("diameter") else None,
            pipeline=pipeline
        )
        session.add(w)
        added += 1
    session.commit()
    session.close()
    return {"added": added, "duplicates": duplicates}

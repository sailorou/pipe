import pandas as pd
from sqlalchemy import func
from db import Session
from models import Weld, TestRecord, Pipeline


def summary_fw_sw_by_pipeline():
    session = Session()
    rows = session.query(
        Pipeline.name,
        func.sum(func.case([(Weld.weld_type.like('%FW%'), 1)], else_=0)).label('fw_count'),
        func.sum(func.case([(Weld.weld_type.like('%SW%'), 1)], else_=0)).label('sw_count'),
        func.count(Weld.id).label('total_welds')
    ).join(Weld, Weld.pipeline_id == Pipeline.id).group_by(Pipeline.name).all()
    df = pd.DataFrame([dict(name=r[0], fw_count=r[1], sw_count=r[2], total_welds=r[3]) for r in rows])
    session.close()
    return df


def export_summary_excel(path):
    df = summary_fw_sw_by_pipeline()
    df.to_excel(path, index=False)

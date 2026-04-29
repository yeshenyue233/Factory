from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.schemas import MaterialUpsert
from backend.services.knowledge_service import ingest_document
from backend.services.material_service import upsert_material

router = APIRouter(prefix="/api/v1", tags=["seed"])


@router.post("/seed")
def seed(db: Session = Depends(get_db)):
    # 使用用户已确认的 4.25 原料口径，适合作为岩棉配方演示默认数据。
    materials = [
        MaterialUpsert(
            name="飞灰",
            category="industrial_waste",
            oxides={"Fe2O3": 1.783, "MgO": 3.644, "CaO": 38.898, "Al2O3": 2.900, "SiO2": 12.407, "Na2O": 2.569, "K2O": 3.485, "TiO2": 0.306},
            moisture=1.21,
            loi=26.58,
            residual_factor=0.725316,
            remark="4.25 造粒飞灰",
        ),
        MaterialUpsert(
            name="玄武岩",
            category="rock",
            oxides={"Fe2O3": 11.995, "MgO": 11.684, "CaO": 13.535, "Al2O3": 11.301, "SiO2": 43.328, "Na2O": 0.999, "K2O": 0.522, "TiO2": 0.962},
            moisture=0.22,
            loi=1.61,
            residual_factor=0.981735,
            remark="1-2公分新料仓",
        ),
        MaterialUpsert(
            name="水渣",
            category="slag",
            oxides={"Fe2O3": 0.328, "MgO": 9.995, "CaO": 40.900, "Al2O3": 17.951, "SiO2": 33.854, "Na2O": 0.306, "K2O": 0.371, "TiO2": 0.699},
            moisture=8.47,
            loi=0.0,
            residual_factor=0.9153,
            remark="4.21料仓水渣 1-3mm",
        ),
        MaterialUpsert(
            name="煤矸石",
            category="gangue",
            oxides={"Fe2O3": 5.293, "MgO": 1.172, "CaO": 4.627, "Al2O3": 19.283, "SiO2": 54.488, "Na2O": 0.389, "K2O": 2.053, "TiO2": 0.804},
            moisture=1.54,
            loi=11.39,
            residual_factor=0.872454,
            remark="1-2公分煤矸石",
        ),
    ]

    for m in materials:
        upsert_material(db, m)

    docs = [
        {
            "title": "冲天炉液位异常处理 SOP",
            "content": "当冲天炉液位低于35时，先检查五口下料频率、原料粒度、水分、堵料、架桥风险；确认出料流量是否异常。处理过程应避免人员靠近高温流槽。",
            "tags": ["冲天炉", "液位", "SOP"],
        },
        {
            "title": "岩棉酸度系数 MK 控制规范",
            "content": "岩棉生产中酸度系数 MK 通常按 (SiO2 + Al2O3) / (CaO + MgO) 计算。目标区间建议结合产品标准和现场经验控制。本系统默认目标区间为 1.80-1.85。",
            "tags": ["MK", "配方", "岩棉"],
        },
        {
            "title": "水渣含水率波动处理建议",
            "content": "水渣含水率升高会影响有效投料量和炉况稳定。配方计算应使用湿料扣水后的有效残留量，现场应加强水分检测和堆场管理。",
            "tags": ["水渣", "含水率", "配方"],
        },
        {
            "title": "离心机巡检要点",
            "content": "离心机巡检重点包括转速、振动、轴承温度、皮带松紧、轮毂磨损、冷却水和变频器报警。转速波动会影响纤维细度和棉毡均匀性。",
            "tags": ["离心机", "设备", "维护"],
        },
    ]
    for d in docs:
        ingest_document(db, d["title"], d["content"], source="seed", tags=d["tags"])

    return {"message": "FactoryGPT 示例数据已初始化", "materials": [m.name for m in materials], "docs": [d["title"] for d in docs]}

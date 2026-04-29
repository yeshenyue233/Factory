from backend.tools.anomaly import analyze_production_metrics


def test_anomaly_high_mk():
    result = analyze_production_metrics({"mk": 1.95, "melt_temperature": 1480})
    assert result["risk_level"] in ["warning", "high"]
    assert result["anomaly_score"] > 0

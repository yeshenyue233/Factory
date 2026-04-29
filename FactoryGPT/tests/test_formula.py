from backend.tools.formula import MaterialChemistry, calculate_rockwool_formula


def test_calculate_formula():
    chem = {
        "A": MaterialChemistry(name="A", oxides={"SiO2": 50, "Al2O3": 10, "CaO": 30, "MgO": 10}, residual_factor=1),
        "B": MaterialChemistry(name="B", oxides={"SiO2": 40, "Al2O3": 10, "CaO": 40, "MgO": 10}, residual_factor=1),
    }
    result = calculate_rockwool_formula({"A": 100, "B": 100}, chem)
    assert result["mk"] > 0
    assert "normalized_oxides" in result

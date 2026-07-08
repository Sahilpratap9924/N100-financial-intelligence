from src.analytics import opm_validator


def test_output_path_is_resolved_from_project_root():
    assert opm_validator.OUTPUT_DIR == opm_validator.PROJECT_ROOT / "output"
    assert opm_validator.OUTPUT_PATH == opm_validator.OUTPUT_DIR / "opm_validation.csv"

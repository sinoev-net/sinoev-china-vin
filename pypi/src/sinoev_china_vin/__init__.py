"""Offline decoder and validator for China-built EV and NEV VINs."""

from .core import (
    CHINA_L_VIN_PATTERN,
    CHINA_WMI_CATALOG,
    H_PREFIX_WMIS,
    SINOEV_PUBLIC_ORIGIN,
    STANDARD_VIN_PATTERN,
    WMI_BY_CODE,
    analyze_china_vin,
    build_sinoev_vin_url,
    decode_model_year,
    extract_china_vins_from_text,
    is_sample_vin,
    is_valid_vin_check_digit,
    normalize_vin,
    suggest_vin_fixes,
    vin_check_digit,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "CHINA_L_VIN_PATTERN",
    "CHINA_WMI_CATALOG",
    "H_PREFIX_WMIS",
    "SINOEV_PUBLIC_ORIGIN",
    "STANDARD_VIN_PATTERN",
    "WMI_BY_CODE",
    "analyze_china_vin",
    "build_sinoev_vin_url",
    "decode_model_year",
    "extract_china_vins_from_text",
    "is_sample_vin",
    "is_valid_vin_check_digit",
    "normalize_vin",
    "suggest_vin_fixes",
    "vin_check_digit",
]

from __future__ import annotations

from pathlib import Path

import pefile


def _safe_int(value: int | None) -> int:
    return int(value) if value is not None else 0


def extract_pe_features(file_path: Path) -> dict[str, int | float | bool]:
    """Extract compact PE-header and section statistics for malware feature engineering."""
    try:
        pe = pefile.PE(str(file_path), fast_load=True)
    except pefile.PEFormatError:
        return {
            "is_pe": False,
            "machine": 0,
            "number_of_sections": 0,
            "time_date_stamp": 0,
            "entry_point": 0,
            "image_base": 0,
            "subsystem": 0,
            "dll_characteristics": 0,
            "size_of_image": 0,
            "import_count": 0,
            "export_count": 0,
            "section_entropy_mean": 0.0,
            "section_entropy_max": 0.0,
        }

    pe.parse_data_directories(
        directories=[
            pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"],
            pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_EXPORT"],
        ]
    )

    section_entropies = [float(section.get_entropy()) for section in pe.sections] if pe.sections else [0.0]

    import_count = 0
    if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
        import_count = sum(len(entry.imports) for entry in pe.DIRECTORY_ENTRY_IMPORT)

    export_count = 0
    if hasattr(pe, "DIRECTORY_ENTRY_EXPORT") and pe.DIRECTORY_ENTRY_EXPORT.symbols:
        export_count = len(pe.DIRECTORY_ENTRY_EXPORT.symbols)

    return {
        "is_pe": True,
        "machine": _safe_int(pe.FILE_HEADER.Machine),
        "number_of_sections": _safe_int(pe.FILE_HEADER.NumberOfSections),
        "time_date_stamp": _safe_int(pe.FILE_HEADER.TimeDateStamp),
        "entry_point": _safe_int(pe.OPTIONAL_HEADER.AddressOfEntryPoint),
        "image_base": _safe_int(pe.OPTIONAL_HEADER.ImageBase),
        "subsystem": _safe_int(pe.OPTIONAL_HEADER.Subsystem),
        "dll_characteristics": _safe_int(pe.OPTIONAL_HEADER.DllCharacteristics),
        "size_of_image": _safe_int(pe.OPTIONAL_HEADER.SizeOfImage),
        "import_count": import_count,
        "export_count": export_count,
        "section_entropy_mean": float(sum(section_entropies) / len(section_entropies)),
        "section_entropy_max": float(max(section_entropies)),
    }

import importlib

# Dipakai juga oleh berkas konfigurasi deploy; path harus tetap bisa diimpor.
EXPORTERS = {
    "csv": "reports.services.export_csv",
    "tsv": "reports.services.export_tsv",
}


def get_exporter(kind: str):
    module_path, _, attr = EXPORTERS[kind].rpartition(".")
    return getattr(importlib.import_module(module_path), attr)

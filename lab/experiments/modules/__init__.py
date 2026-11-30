"""Onaylı deney modülleri. Her modül `run(params: dict) -> dict` sağlar ve
{"metrics": {...}, "correct": bool, "notes": str} döndürür.
Yeni modül yalnız PR + sahibin onayı ile ve config/lab.yaml izin listesine eklenerek çalışır."""

# SAVRAN Autonomous Discovery Lab

Sıfır bütçeli, GitHub Actions üzerinde kendi kendine çalışan araştırma ve deney laboratuvarı.

- Her gün arXiv'den yeni çalışmaları tarar (ücretsiz, anahtarsız).
- Yalnız izin listesindeki deneyleri süre sınırıyla çalıştırır, gerçek ölçümleri kaydeder.
- Her hafta başarısızlıklar dahil kanıt sınıflı (A–F) rapor üretir.

```bash
pip install -r requirements-dev.txt
python -m lab validate
python -m lab experiment run all
python -m lab report weekly
python -m pytest -q && python scripts/security_check.py
```

Belgeler: [Görev](docs/GOREV.md) · [Kurulum](docs/KURULUM.md) · [Android](docs/ANDROID.md) ·
[Limitler](docs/LIMITLER.md) · [Devir notu](HANDOFF.md)

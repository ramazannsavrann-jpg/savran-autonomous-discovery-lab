# SAVRAN AUTONOMOUS DISCOVERY LAB

Bütün SAVRAN projelerine (Virtual Chip, AI SaaSavran, Mathematical Discovery, Future Technologies, gelecektekiler)
hizmet eden sıfır bütçeli araştırma, hipotez ve deney laboratuvarı.

- Kurallar: `CLAUDE.md` · Devir / sıradaki işler: `HANDOFF.md`
- Projeler: `projects/*.yaml` · Ayarlar, bütçe ve izinli deneyler: `config/lab.yaml`
- Araştırma hafızası: `research/` (inbox, hypotheses, experiments, results, discoveries, failed-attempts)

Durum (2026-11-30): v0.1 çekirdek + CLI, haftalık rapor, 100 ağsız test, güvenlik denetimi ve
4 GitHub Actions workflow'u (bkz. `HANDOFF.md`). Workflow'lar GitHub'da henüz çalıştırılmadı.

```bash
pip install -r requirements-dev.txt
python -m lab projects                      # ayarları doğrula
python -m lab scan                          # araştırma taraması
python -m lab experiment run --scheduled    # izinli deneyler
python -m lab report --previous             # haftalık rapor
python scripts/security_check.py && python -m pytest -q
```

Belgeler: [Kurulum](docs/KURULUM.md) · [Android](docs/ANDROID.md) · [Limitler](docs/LIMITLER.md) · [Görev](docs/GOREV.md)

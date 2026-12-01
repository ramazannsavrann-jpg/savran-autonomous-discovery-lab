# SAVRAN AUTONOMOUS DISCOVERY LAB

Bütün SAVRAN projelerine (Virtual Chip, AI SaaSavran, Mathematical Discovery, Future Technologies, gelecektekiler)
hizmet eden sıfır bütçeli araştırma, hipotez ve deney laboratuvarı.

- Kurallar: `CLAUDE.md` · Devir / sıradaki işler: `HANDOFF.md`
- Projeler: `projects/*.yaml` · Ayarlar, bütçe ve izinli deneyler: `config/lab.yaml`
- **Mobil panel:** https://ramazannsavrann-jpg.github.io/savran-autonomous-discovery-lab/ (`site/`, `python -m lab dashboard`)
- Araştırma hafızası: `research/` (inbox, hypotheses, experiments, results, discoveries, failed-attempts)

**Amaç:** belirli bir alana bağlı olmadan **yeni hipotez ve keşif üretmek**: literatürde birbirine hiç
bağlanmamış fikirleri bulmak, bilgisayarla varsayım aramak, yapılmamış deneyleri tasarlayıp ölçmek. Çip, yapay
zekâ, matematik ve gelecek teknolojileri bu altyapıyı kullanan projelerdir; laboratuvarın kendisi bunlardan
birine ait değildir. Her sonuç A–F kanıt sınıfıyla yazılır; keşif uydurulmaz (bkz. `docs/KESIF.md`).

Durum (2026-12-01): 7 kaynaklı günlük tarama, rakip takibi, fırsat ve deney önerisi üretimi, tekrarlı ölçüm,
keşif kapısı, Lean 4 denetimi; 4 veri workflow'u + CI + formal GitHub Actions'ta çalışıyor (kayıtlar
`research/actions-log.jsonl`). Ayrıntı ve sıradaki işler: `HANDOFF.md`.

```bash
pip install -r requirements-dev.txt
python -m lab projects                      # ayarları doğrula
python -m lab scan                          # araştırma taraması
python -m lab experiment run --scheduled    # izinli deneyler
python -m lab report --previous             # haftalık rapor
python -m lab conjectures run --profile all # formül avı + literatür kontrolü (Cohen 2026 sözlüğü)
python -m lab gaps --backtest               # boşluk motorunun geriye dönük testi (kesim 2018)
python -m lab dashboard --out _site/dashboard.json   # mobil panel verisi
python scripts/security_check.py && python -m pytest -q
```

Belgeler: [Kurulum](docs/KURULUM.md) · [Android](docs/ANDROID.md) · [Limitler](docs/LIMITLER.md) · [Görev](docs/GOREV.md)

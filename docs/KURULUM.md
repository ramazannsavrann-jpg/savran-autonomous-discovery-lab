# Kurulum

Bütçe **sıfır**: ücretli API, Claude API çağrısı, ücretli sunucu/veritabanı/runner yok. Laboratuvar ya
GitHub Actions'ın ücretsiz standart `ubuntu-latest` runner'ında ya da kendi bilgisayarınızda çalışır.
Telefondan yönetim için: [ANDROID.md](ANDROID.md) · Sınırlar: [LIMITLER.md](LIMITLER.md)

## 1. GitHub tarafı (bir kez, telefondan da yapılabilir)

1. PR'ı birleştirin. Zamanlanmış (`schedule`) workflow'lar **yalnız varsayılan dalda (`main`)** çalışır.
2. **Settings → Actions → General**
   - *Actions permissions*: "Allow all actions…" ya da en azından GitHub'ın kendi eylemleri
     (`actions/checkout`, `actions/setup-python`).
   - *Workflow permissions*: varsayılan "Read" kalabilir. Veri yazan üç workflow `permissions: contents: write`
     ile yetkiyi kendisi ister. Hesap/kuruluş ayarı buna izin vermezse "Read and write" seçin.
3. `main` için dal koruması (branch protection) açarsanız otomasyonun `research/` ve `reports/` commit'leri
   reddedilir. Ya koruma açmayın ya da `github-actions[bot]`'a istisna tanıyın.
4. **Ücret koruması:** *Settings → Billing and plans* → Actions harcama sınırı/bütçesi **0 $** kalsın ve
   hesaba ödeme yöntemi eklemeyin. Böylece özel repoda ücretsiz dakika bitince işler durur, fatura çıkmaz.
5. İlk deneme (elle): **Actions → experiment-runner → Run workflow** → `scheduled`. Sonra
   `daily-research` ve `weekly-report`. Her biri bitince `main`'e bir veri commit'i atar.

| Workflow | Tetik | Ne yapar | Değiştirdiği yer |
|---|---|---|---|
| `ci` | her push, elle | güvenlik denetimi, ayar/proje ve hipotez doğrulama, 160+ ağsız test | hiçbir şey (yalnız okur) |
| `formal` | `formal/**` değişince, elle | Lean 4 ispatlarını denetler (sorry/admit/axiom yasak) | hiçbir şey |
| `daily-research` | her gün 04:17 UTC, elle | arXiv + Crossref + GitHub taraması (zamanlıda bugün tam tarama varsa atlar) | `research/` |
| `weekly-report` | pazartesi 05:41 UTC, elle (`week` girilebilir) | biten ISO haftanın raporu | `reports/`, `research/actions-log.jsonl` |
| `experiment-runner` | çarşamba 03:29 UTC (`scheduled` listesi), elle (deney + `force`) | izinli deneyler | `research/` |

Hepsinde: `runs-on: ubuntu-latest`, `timeout-minutes: 10`, `concurrency`. Veri yazan üçü aynı
`lab-data-writer` grubundadır; aynı anda iki push olmaz. Her çalışma (başarılı/başarısız) süresi ve
bağlantısıyla `research/actions-log.jsonl`'a yazılır; haftalık rapor bunu gösterir.

**Otomasyon yalnız veri commit'ler:** tüm commit/push `scripts/commit_data.sh` üzerinden yapılır. Betik
`research/` ve `reports/` dışında tek bir değişiklik görürse hiçbir şey commit'lemeden durur
(`security_check.py --bot-diff`). Kod, ayar ve güvenlik kuralları yalnız PR + sahibin onayıyla değişir.

## 2. Yerel kurulum (isteğe bağlı, bilgisayar)

Gereksinim: Linux veya macOS, Python ≥ 3.10, git. (Deney kum havuzu `resource`/`preexec_fn` kullanır;
Windows'ta deney motoru çalışmaz — WSL kullanın.)

```bash
git clone https://github.com/ramazannsavrann-jpg/savran-autonomous-discovery-lab.git
cd savran-autonomous-discovery-lab
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python scripts/security_check.py && python -m lab projects && python -m pytest -q
```

## 3. Komutlar

| Komut | Ne yapar |
|---|---|
| `python -m lab projects` | Ayarları ve 4 projeyi doğrular, listeler |
| `python -m lab experiments` | İzinli deneyler, son durumları |
| `python -m lab scan [--project P] [--source arxiv\|crossref\|github] [--skip-if-done]` | Araştırma taraması → `research/inbox/` |
| `python -m lab report [--week 2026-W48 \| --previous]` | Haftalık rapor → `reports/weekly/` |
| `python -m lab experiment run <ad> [--param k=v] [--force]` | İzinli deney (aynı kod+parametre tekrar çalışmaz; `--force` hariç) |
| `python -m lab experiment run --scheduled` | `config/lab.yaml` → `experiments.scheduled` |
| `python -m lab hypothesis new <proje> "<başlık>" [--source URL]` | Hipotez taslağı → `research/hypotheses/<proje>/` |
| `python -m lab hypothesis validate` | Tüm hipotez dosyalarını doğrular |
| `python -m lab hypothesis inputs <proje> [--days 7] [--top 10]` | Son kayıtlardan hipotez girdisi |
| `python -m lab competitors` | Rakip/alternatif teknolojilerin ölçümü → `research/competitors/` |
| `python -m lab opportunities` | Algoritma fırsatları + deney önerileri → `research/opportunities/`, `research/proposals/` |
| `python -m lab stats [<deney>]` | Tekrarlı ölçüm istatistiği (n, ortalama, sd, CV, gerileme) |
| `python -m lab discoveries [--dry-run]` | Keşif kapısı → `research/discoveries/` (yalnız kriteri geçen yeni sonuçlar) |
| `python -m lab experiment run <ad> --until-target` | Bu ortamda 3 başarılı ölçüme kadar tekrarla |

Çıkış kodu: `0` başarılı · `1` iş başarısız (deney/tarama/hipotez) · `2` reddedildi ya da geçersiz girdi.

## 4. Yeni deney eklemek (PR + sahibin onayı)

1. `lab/experiments/modules/<ad>.py`: `run(params) -> {"metrics": {...}, "correct": bool, "notes": str}`.
   Doğruluğu **bilinen bir referansla** kontrol edin. `socket`, `subprocess`, `urllib`, `http`, `ctypes`…
   importu yasaktır (`security_check.py` reddeder; kum havuzu da çalışma anında engeller).
2. `config/lab.yaml` → `experiments.allowed` altına `project`, `timeout_seconds` (≤ 480), `memory_mb`,
   `default_params`. Programlıysa `scheduled` listesine (programlıların süre toplamı ≤ 480 sn).
3. `.github/workflows/experiment-runner.yml` → `options` listesine aynı adı ekleyin (denetim uyumsuzluğu yakalar).
4. `tests/` altına ağsız test; `python scripts/security_check.py && python -m pytest -q`.

## 5. İstek dalı yöntemi (erişilemeyen bir sayfayı GitHub Actions'a indirtmek)

Claude'un çalıştığı ortam bazı siteleri açamayabilir. Bu durumda ağ ayarı istenmez; sayfa GitHub Actions'a indirtilir:

```bash
git checkout -b istek/<ad> origin/main
python -m lab istek-yeni <id> https://ornek.org/sayfa [https://...] --amac "neden gerekli"
git add research/istek/<id>/istek.yaml && git commit -m "istek: <id>" && git push -u origin istek/<ad>
# ~1 dk sonra:
git pull   # research/istek/<id>/sonuc.json + indirilen dosyalar
```

- `istek` workflow'u yalnız `istek/**` dallarında, yalnız `research/istek/**/istek.yaml` değişince çalışır.
- Dal `main`'e göre **yalnız** `research/istek/` altını değiştirmiş olmalı; aksi halde iş reddedilir
  (istek dalı kod/workflow değiştirmek için kullanılamaz).
- Yalnız https GET; özel/yerel IP'ler (yönlendirmeler dahil) engelli; URL başına 5 MB, istek başına 10 URL / 20 MB.
- İndirilen içerik **çalıştırılmaz**, yalnız kaydedilir (CLAUDE.md kuralı). İstek dalları `main`'e birleştirilmez.

## 6. (İsteğe bağlı) Ücretsiz OpenAlex anahtarı — telefondan ~3 dk

Ücretsiz anahtar günlük OpenAlex hakkını $0,10'dan $1'a çıkarır (10×). Kredi kartı istenmez; hak dolarsa ücret
alınmaz, istek 429 ile reddedilir. Laboratuvar anahtarsız da çalışır; anahtar daha büyük keşif taramalarına yer açar.

1. https://openalex.org/signup → hesap aç (e-postadaki bağlantıyı onayla).
2. https://openalex.org/settings/api-key → anahtarı kopyala.
3. GitHub (tarayıcı): repo → **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `OPENALEX_API_KEY` · Secret: kopyaladığın anahtar → **Add secret**.

Anahtar yalnız `daily-research` ve `weekly-report` işlerinde, yalnız api.openalex.org isteklerinde `Authorization`
başlığıyla kullanılır; URL'e, günlüğe ya da commit'e yazılmaz; deney süreçleri göremez.

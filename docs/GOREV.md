# Görev tanımı

**SAVRAN Autonomous Discovery Lab**: sıfır bütçeyle, GitHub Actions üzerinde kendi kendine
çalışan bir araştırma ve deney laboratuvarı.

## Amaç

1. **Literatür taraması:** her gün ücretsiz kaynaklardan (arXiv) ilgili yeni çalışmaları toplamak,
   tekrarları ayıklamak, sezgisel alakaya göre sıralamak.
2. **Deney:** yalnızca `config/lab.yaml` izin listesindeki deneyleri, süre sınırıyla, ayrı süreçte
   çalıştırıp gerçek ölçümleri ve ortam bilgisini kaydetmek.
3. **Raporlama:** her hafta deney sonuçlarını, başarısızlıkları ve literatürü kanıt sınıflarıyla
   (A–F) birlikte tek raporda toplamak.
4. **Başarısızlıktan öğrenme:** her başarısız/zaman aşımlı/reddedilen çalışmayı silinmez günlüğe yazmak.

## Kurallar

- Bütçe 0: ücretli API (Claude API dahil), ücretli sunucu, larger runner yok.
- Workflow'lar: yalnız `ubuntu-latest`, `timeout-minutes` ≤ 10, `concurrency` zorunlu.
- Deneyler yalnız izin listesinden; parametreler yalnız yapılandırmadan.
- Hiçbir sonuç uydurulmaz; her sonuç kanıt sınıfıyla etiketlenir.
- `main`'e doğrudan değişiklik yok; her iş ayrı dal + PR, birleştirme kurucunun onayıyla.

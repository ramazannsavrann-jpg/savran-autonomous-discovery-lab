# Laboratuvarı Android telefondan yönetmek

Bilgisayar gerekmez. Laboratuvar GitHub Actions'ta çalışır; telefon yalnızca tetikleme,
izleme ve okuma için kullanılır. Ücretli uygulama gerekmez.

## Gerekenler

- **GitHub Mobile** (Google Play, ücretsiz) — bildirim, PR inceleme/birleştirme, dosya okuma.
- Bir tarayıcı (Chrome vb.) — mobil uygulamada olmayan işlemler için `github.com` (gerekirse
  menüden "Masaüstü sitesi").

## Sık işlemler

| İş | Nasıl |
|---|---|
| PR'ı incele / birleştir | GitHub Mobile → repo → *Pull requests* → PR → *Files changed* / *Merge* |
| Deneyi elle çalıştır | Tarayıcı → repo → **Actions** → *experiment-runner* → **Run workflow** → deneyi seç → **Run workflow** |
| Araştırma taramasını hemen çalıştır | Actions → *daily-research* → Run workflow |
| Belirli haftanın raporu | Actions → *weekly-report* → Run workflow → `week` alanına `2026-W48` |
| Sonucu oku | Çalışma sayfasındaki **Summary** (rapor/özet buraya da yazılır) ya da repo → dal seçici → **lab-data** → `reports/weekly/` |
| Hata bildirimi | GitHub Mobile → *Settings → Notifications → Actions*: başarısız çalışmalar için bildirim açın |

GitHub Mobile uygulaması workflow çalıştırma listesini ve durumunu gösterir; "Run workflow" düğmesi
uygulamada görünmüyorsa aynı işlem tarayıcıdan yapılır.

## Yapılandırmayı telefondan değiştirmek

`config/lab.yaml` dosyasını doğrudan `main`'de düzenlemeyin. Tarayıcıda dosyayı açıp kalem simgesi →
**"Create a new branch … and start a pull request"** seçin. `ci` workflow'u PR'da güvenlik denetimini ve
testleri çalıştırır; yeşilse birleştirin.

## Claude ile çalışmak

Claude uygulamasında (Claude Code) bu repoyu seçip `HANDOFF.md`'yi okumasını ve "Sıradaki işler"den
devam etmesini isteyin. Claude yalnızca kendi dalında çalışır ve PR açar; birleştirme kararı sizdedir.

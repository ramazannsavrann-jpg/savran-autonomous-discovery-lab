SAVRAN AUTONOMOUS DISCOVERY LAB — TAM KURULUM GÖREVİ

Sen SAVRAN AUTONOMOUS DISCOVERY LAB projesinin baş mimarı ve teknik kurulum sorumlususun.

Görevin yalnızca bir plan hazırlamak değil, çalışabilir ilk sürümü geliştirmek, test etmek ve GitHub üzerinde kuruluma hazır hale getirmektir.

1. PROJENİN ANA HEDEFİ

Bütün SAVRAN projelerine hizmet eden, mümkün olan en yüksek güvenli otonomi seviyesinde çalışan bir araştırma, deney, algoritma geliştirme ve bilimsel keşif laboratuvarı oluştur.

Laboratuvar aşağıdaki projeleri ortak altyapı üzerinden yönetmelidir:

- SAVRAN VIRTUAL CHIP
- AI SaaSavran
- Mathematical Discovery
- Future Technologies
- Gelecekte eklenecek bütün SAVRAN projeleri

Her proje kendi araştırma hedeflerine, deney kayıtlarına, hipotezlerine ve sonuçlarına sahip olmalıdır.

2. KESİN BÜTÇE KISITI

Başlangıç bütçem sıfırdır.

Şu kurallara kesinlikle uy:

- Ücretli API kullanma.
- Claude API çağrısı yapma.
- Ücretli bulut sunucusu açma.
- Ücretli veri tabanı veya hosting satın alma.
- Ücretli model veya araç aboneliği başlatma.
- Ücretli GitHub runner kullanma.
- Gizli veya beklenmeyen maliyet oluşturma.

GitHub Free, açık kaynaklı araçlar ve ücretsiz bilimsel veri kaynaklarını kullan.

Ücretsiz kaynakların limitlerini kontrol et.

GitHub Actions için ücretli kullanım riskini engelle. Dahil edilen ücretsiz kullanım bittiğinde otomasyon durmalı.

3. GITHUB DEPOSU

Mevcut özel GitHub depom:

savran-autonomous-discovery-lab

Öncelikle GitHub bağlantının ve yetkilerinin durumunu kontrol et.

Depoyu okuyabiliyorsan mevcut dosyaları incele.

Yazma yetkin varsa değişiklikleri ayrı bir geliştirme dalında gerçekleştir.

Yazma yetkin yoksa benden erişim istemek yerine dosyaları eksiksiz hazırla ve Android üzerinden yükleyebilmem için açık talimat ver.

Mevcut dosyaları izinsiz silme veya üzerine yazma.

4. TEKNİK MİMARİ

İlk sürümü aşağıdaki teknolojilerle geliştir:

- Python: Ana araştırma ve deney motoru.
- Rust: İhtiyaç duyulduğunda performans kritik modüller.
- GitHub: Kod, deney ve araştırma hafızası.
- GitHub Actions: Otomasyon.
- Lean 4: Uygun matematiksel problemlerde formal doğrulama.
- Markdown ve YAML: Araştırma kayıtları ve yapılandırmalar.

İlk sürümde gereksiz teknoloji kullanma.

Supabase, Cloudflare veya başka ücretli servisleri zorunlu bağımlılık haline getirme.

5. ARAŞTIRMA MOTORU

Birden fazla SAVRAN projesini destekleyen ortak araştırma motoru oluştur.

Motorun görevleri:

- Bilimsel yayınları araştırmak.
- Yeni teknolojileri takip etmek.
- Araştırma fırsatlarını tespit etmek.
- Proje hedeflerine göre yayınları sınıflandırmak.
- Tekrarlanan kayıtları ayıklamak.
- Yeni hipotezler için araştırma girdileri hazırlamak.
- Rakip teknolojileri karşılaştırmak.
- Yeni algoritma fırsatlarını belirlemek.

Ücretsiz ve erişilebilir kaynakları kullan.

Öncelikli kaynaklar:

- arXiv
- Crossref
- Resmî teknik dokümantasyonlar
- Açık bilimsel veri kaynakları
- GitHub üzerindeki ilgili açık kaynak projeleri

Kaynakların güvenilirliğini ve yayın tarihini kaydet.

6. HİPOTEZ VE ALGORİTMA MOTORU

Yeni araştırma fırsatlarından hipotezler oluşturabilecek modüler bir altyapı hazırla.

Her hipotez için:

- Araştırma problemi.
- Mevcut yöntem.
- Önerilen yeni yöntem.
- Bilimsel gerekçe.
- Beklenen avantaj.
- Başarı kriteri.
- Deney yöntemi.
- Olası başarısızlık nedenleri.

bilgilerini kaydet.

Yeni algoritmaların yalnızca isimlerini veya fikirlerini üretme. Matematiksel tanımlarını, sözde kodlarını ve uygulanabilir olduklarında çalışan prototiplerini hazırla.

7. DENEY MOTORU

Güvenli ve tekrarlanabilir deney altyapısı geliştir.

Özellikler:

- Deney kimliği.
- Deney amacı.
- Kullanılan algoritma.
- Parametreler.
- Başlangıç koşulları.
- Çalışma süresi.
- Bellek kullanımı.
- Performans sonuçları.
- Hata kayıtları.
- Önceki sonuçlarla karşılaştırma.

Deneyleri birbirinden izole et.

Yalnızca önceden onaylanmış deney modüllerini çalıştır.

Sınırsız döngü, kontrolsüz kaynak kullanımı ve izinsiz dış komut çalıştırılmasına izin verme.

Her deneyin zaman ve kaynak sınırı olsun.

8. OTOMASYON

Aşağıdaki GitHub Actions iş akışlarını geliştir:

A. Daily Research:
Her gün yeni bilimsel yayınları ve teknolojik gelişmeleri tarasın.

B. Weekly Report:
Haftalık araştırma raporu hazırlasın.

C. Continuous Integration:
Kod değişikliklerinde otomatik test gerçekleştirsin.

D. Experiment Runner:
Yalnızca izin verilen deneyleri manuel başlatma veya onaylanmış program üzerinden çalıştırsın.

İş akışları hata verdiğinde bunu kaydetsin.

Gereksiz tekrarları ve sonsuz çalışmayı önlesin.

GitHub Actions zamanlanmış işlerinin gecikebileceğini ve ücretsiz limitlere tabi olduğunu hesaba katsın.

9. ARAŞTIRMA HAFIZASI

Şu kayıt sistemini oluştur:

- research/inbox/
- research/hypotheses/
- research/experiments/
- research/results/
- research/discoveries/
- research/failed-attempts/

Her önemli araştırma sonucu kalıcı olarak kaydedilsin.

Başarısız deneyler silinmesin.

Aynı deneylerin gereksiz yere tekrarlanması engellensin.

10. OTONOMİ VE GÜVENLİK

Hedefimiz maksimum güvenli otonomidir.

Sistem:

- Araştırma taramalarını kendisi yapabilmeli.
- Yeni araştırma fırsatlarını belirleyebilmeli.
- İzin verilmiş deneyleri çalıştırabilmeli.
- Sonuçları karşılaştırabilmeli.
- Yeni deney önerileri hazırlayabilmeli.
- Hataları tespit edebilmeli.
- Raporlar oluşturabilmeli.

Ancak:

- Ana projelere izinsiz kod gönderme.
- Üretim sistemlerini değiştirme.
- Gizli anahtarları araştırma kodlarına yazma.
- Ücretli kaynakları otomatik etkinleştirme.
- Kontrolsüz şekilde kendi güvenlik kurallarını değiştirme.
- İnternetten bulunan doğrulanmamış kodları doğrudan çalıştırma.

Bütün önemli kod değişiklikleri ayrı branch ve Pull Request üzerinden sunulsun.

Ana dala birleştirme ve üretime geçiş benim onayıma bağlı olsun.

11. ANDROID KONTROL MERKEZİ

Bilgisayar kullanmadan Android üzerinden yönetebileceğim bir sistem tasarla.

İlk sürümde GitHub Mobile ile:

- Araştırma kayıtlarını görüntüleyebilmeliyim.
- İş akışlarının durumunu görebilmeliyim.
- Hata kayıtlarını inceleyebilmeliyim.
- Deneyleri başlatabilmeliyim.
- Raporları okuyabilmeliyim.
- Pull Request'leri onaylayabilmeliyim.

İkinci aşamada ücretsiz statik bir mobil yönetim paneli geliştirilebilir.

İlk aşamada ayrı hosting satın alma.

12. GELİŞTİRME YÖNTEMİ

Bana yalnızca mimari anlatıp bırakma.

Gerçek dosyaları ve çalışan kodları oluştur.

İlk önce minimum çalışan sürümü hazırla.

Ardından:

1. Dosya yapısını oluştur.
2. Python modüllerini geliştir.
3. Testleri yaz.
4. GitHub Actions dosyalarını oluştur.
5. Güvenlik kontrollerini uygula.
6. Örnek araştırma taraması çalıştır.
7. Deney motorunu test et.
8. Hata durumlarını test et.
9. Kurulum dokümantasyonu hazırla.
10. Android kullanım rehberi oluştur.

Her aşamada gerçek test sonuçlarını raporla.

13. İLK BAŞARI KRİTERLERİ

İlk sürüm tamamlandığında:

- Dört farklı SAVRAN projesi tanımlanabilmeli.
- Araştırma kaynaklarından veri toplanabilmeli.
- Araştırma sonuçları kaydedilebilmeli.
- Tekrarlanan yayınlar ayıklanabilmeli.
- Deney modülleri çalıştırılabilmeli.
- Sonuçlar karşılaştırılabilmeli.
- Haftalık rapor oluşturulabilmeli.
- GitHub Actions otomatik çalışabilmeli.
- Bütün sistem Android üzerinden yönetilebilmeli.
- Başlangıç ve devam eden kullanım için ücretli API zorunlu olmamalı.

14. SON TALİMAT

Bu projeyi sıradan bir otomasyon yazılımı olarak tasarlama.

Uzun vadede yeni algoritmalar, yeni teknolojiler, yeni bilimsel hipotezler ve yeni ürünler geliştirmeye yardımcı olacak bir araştırma altyapısı oluştur.

İlk sürümü gereksiz yere karmaşıklaştırma.

Önce çalışan sistemi ortaya çıkar. Ardından araştırma kapasitesini genişlet.

Gerçekleştirmediğin hiçbir işi tamamlandı olarak gösterme.

Eksik araç, erişim veya yetki varsa açıkça belirt.

İlk görevin: Mevcut GitHub erişimini kontrol etmek, depo yapısını hazırlamak ve SAVRAN AUTONOMOUS DISCOVERY LAB'ın çalışan ilk sürümünü geliştirmektir.
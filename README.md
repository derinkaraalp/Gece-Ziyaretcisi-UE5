# Gece Ziyaretçisi · Unreal Engine 5

**İlk deneme · Müze holü**
Deniz’in önünde Dr. Suna’nın düşürdüğü kart duruyor. Kartı bul ve turkuaz ışıklı personel kapısına ulaş.

![Müze holündeki Deniz ve yerde duran kart](Hol-Blender.png)

*Blender’da paketteki FBX dosyalarından oluşturulan önizleme. Unreal’daki ışık ve renkler farklı olabilir.*

Bu paket yeni bir Unreal Engine 5 **Third Person Blueprint** projesinde müze haritasını oluşturan bir editör eklentisidir. Hazır bir EXE veya bağımsız bir `.uproject` içermez. Epic’in şablonu senin bilgisayarındaki Unreal kurulumundan gelir. Kart, yürüme animasyonu ve denemenin sonu editörün Play modunda Python ile çalışacak şekilde tasarlandı. Bunları Windows için paketlenmiş oyuna aktarmak ayrı bir geliştirme adımıdır.

## Windows 11’de ilk kurulum

1. [Epic Games Launcher](https://www.unrealengine.com/download) üzerinden kararlı bir Unreal Engine 5 sürümü kur. Kurulum seçeneklerinde **Templates and Feature Packs** seçili kalsın. Visual Studio, ayrı bir Python kurulumu veya Blender gerekmez.
2. Unreal’da **Games → Third Person → Blueprint** seç. Varsa **Variant → None** kullan. **Desktop** ve **Scalable** seç. Yeni ve boş bir proje oluştur. Örnek proje adı `GeceUE`. Şablon açılınca kaydet ve Unreal’ı kapat.
3. [ZIP dosyasını indir](https://github.com/derinkaraalp/Gece-Ziyaretcisi-UE5/archive/refs/heads/main.zip) ve **Tümünü ayıkla** seç. Dosya Gezgini’nde yeni projedeki `GeceUE.uproject` dosyasını çıkardığın klasördeki **Kur.cmd** üzerine sürükle. Hedefi kontrol edip **E** ile onayla. Komut yalnızca projeye `Plugins/GeceMuze` klasörünü kopyalar. Var olan eklentinin üzerine yazmaz.
4. Projeyi tekrar aç. **Tools → Execute Python Script** ile proje dizinindeki `Plugins/GeceMuze/MuzeyiKur.py` dosyasını seç. Oluşturma sorusuna evet de. İlk açılışta shader derlemesi ve dosya aktarımı bitene kadar bekle.
5. Harita hazır mesajı geldiğinde **Play → Selected Viewport** ile başlat. Oyun alanına bir kez tıkla. Sonraki akşamlarda Content Browser üzerinden **Content → Gece01 → L_MuzeHolu** haritasını açabilirsin.

**Elle kurulum** için 3. adımda komut dosyası yerine yalnızca `GeceMuze` klasörünü yeni proje dizininde oluşturduğun `Plugins` klasörüne kopyala. Dosya yolu `GeceUE/Plugins/GeceMuze/GeceMuze.uplugin` şeklinde olmalı. Ardından 4. adıma geç.

## İlk oyun testi

| Ne yapmalı? | Beklenen sonuç |
|---|---|
| WASD ve fareyle hareket et | Kamera Deniz’in arkasında. Yatay görüş açısı 96°, kamera kolu 4,55 m. |
| Akvaryuma doğru yürü | Karakter akvaryumun içinden geçmez. |
| Kartı almadan turkuaz ışıklı kapıya git | Deniz kartı araması gerektiğini söyler. |
| Kartın 94 cm yakınına gel | Kart otomatik alınır, ışığı söner ve kısa bir mesaj çıkar. |
| Turkuaz ışıklı kapıya geri dön | Kilidin açıldığına dair mesajla ilk deneme biter. Kapıdan sonraki koridor bu sürümün dışında. |
| Esc ile çık, tekrar Play’e bas | Kart başlangıç konumuna döner. |

## Bir sorun çıkarsa

- **Execute Python Script görünmüyorsa** Edit → Plugins içinde **Python Editor Script Plugin** ve **Editor Scripting Utilities** eklentilerini etkinleştir. Editörü yeniden başlat.
- **BP_ThirdPersonCharacter bulunamadıysa** proje oluştururken varsayılan Third Person şablonunu ve varsa None varyantını seç. Boş proje veya yeniden adlandırılmış karakter kullanma.
- **Kurulum sırasında hata çıkarsa** Window → Output Log içindeki ilk hata metnini, UE sürümünü ve hangi adımda olduğunu kaydet. Yarım kalan haritayı kaydetmeden kapat. Yeniden deneme için temiz bir Third Person projesi kullan. Mevcut harita ve kişisel projelerin üzerine yazma.
- **Hareket var ama kart alınmıyorsa** editörde Selected Viewport kullandığını ve projenin Plugins dizinindeki eklentinin etkin olduğunu kontrol et. MuzeyiKur.py dosyasını tekrar çalıştırmak oyun testini yeniden bağlar.
- **Bellek veya performans sorunu olursa** Engine Scalability Settings değerini Medium veya Low yap. İlk testte arka planda Blender ve başka bir Unreal projesini açık bırakma. Shader derlenirken görülen geçici takılmaları not et.

## Kapsam ve doğrulama

Bu kaynak paketinde 9 FBX, 512 × 512 renk paleti, 18 çarpışma kutusu ve gölge üreten iki ışık bulunur. Deniz’in kolları ve bacakları ayrı parçalardır. Animasyon yürüyüş hızına göre hesaplanır. Henüz tam bir iskelet, nöbetçi veya devam bölümü yoktur.

Blender 4.3.2 ile dokuz FBX yeniden içe aktarılarak ölçü, yüzey, malzeme yuvası ve UV kanalı kontrolleri yapıldı. Python testleri oyun kurallarını ve bir geçiş rotasını denetler. Windows ve Unreal Editor içinde çalıştırma henüz doğrulanmadı.

- `GeceMuze/Hazir` içe aktarılacak dosyaları içerir.
- `GeceMuze/Content/Python/gece_core.py` sahne ölçülerini ve kart kurallarını tanımlar.
- `gece_import.py` haritayı, malzemeleri, karakteri ve ışıklandırmayı oluşturur.
- `gece_pie.py` Play In Editor sırasında hareketi ve olayları izler.
- `Tools` içinde, [Godot sürümündeki kaynak modellerden](https://github.com/derinkaraalp/Gece-Ziyaret-isi/tree/main/assets/models) dosyaları yeniden üretme araçları yer alır. Oyunu denemek için bu adım gerekli değildir.

Geliştirici kontrollerini depo kökünden çalıştırabilirsin.

```sh
python -B -m unittest discover -s Tests -v
blender -b --factory-startup --python-exit-code 1 --python Tools/export_ue.py -- ../Gece-Ziyaret-isi/assets/models
blender -b --factory-startup --python-exit-code 1 --python Tools/check_render.py
```

[Tarayıcıdaki Godot denemesini oyna](https://gece-ziyaretcisi.localmink6.chatgpt.site)

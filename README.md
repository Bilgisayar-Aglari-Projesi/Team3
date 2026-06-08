# NetProbe

**UDP Tabanlı Güvenilir Dosya Aktarımı, Trafik İzleme ve Ağ Performans Analiz Platformu**

> Bursa Teknik Üniversitesi — Bilgisayar Mühendisliği Bölümü  
> Bilgisayar Ağları Dersi Dönem Projesi

---

## Proje Hakkında

NetProbe, UDP protokolü üzerine uygulama katmanında güvenilir dosya aktarımı sağlayan, aktarım sürecini loglayan ve ağ performans metriklerini analiz eden bir dönem projesidir.

UDP protokolü doğası gereği bağlantısızdır ve TCP'deki gibi hazır güvenilirlik mekanizmaları sunmaz. Bu projede UDP üzerinde aşağıdaki mekanizmalar uygulama katmanında gerçekleştirilmiştir:

- Paketleri sıra numarası ile gönderme
- Her paket için ACK alma
- ACK gelmezse timeout sonrası yeniden gönderim yapma
- Yapay paket kaybı ile ağ koşullarını test etme
- Aktarım sonunda SHA-256 hash ile dosya bütünlüğünü doğrulama
- Log dosyaları üzerinden performans metrikleri çıkarma
- RTT ve olay sayıları için analiz çıktıları üretme

---

## Proje Yapısı

```text
NetProbe-Team3/
│
├── client/
│   └── client.py
│
├── server/
│   └── server.py
│
├── analysis/
│   ├── analyzer.py
│   └── results/
│       ├── metrics_summary.csv
│       ├── event_counts.csv
│       ├── rtt_values.csv
│       ├── event_counts.png
│       └── rtt_per_packet.png
│
├── logs/
│   └── client_log.csv
│
├── received/
│
├── test_dosyalari/
│   ├── test1.txt
│   ├── test2.txt
│   ├── test3.txt
│   └── test4.txt
│
├── log_template.json
├── config.py
├── log.py
├── requirements.txt
└── README.md
```

## Kurulum

### Gereksinimler

- Python 3.8+
- pip

### Bağımlılıkları Yükleme

```bash
pip install -r requirements.txt
```

Kullanılan temel bağımlılıklar:

```text
matplotlib
pandas
```

Ayrıca `socket`, `csv`, `time`, `argparse`, `random`, `hashlib`, `os`, `json` ve `datetime` gibi modüller Python standart kütüphanesinden kullanılmıştır.

---

## Kullanım

### 1. Sunucuyu Başlatma

İlk terminalde sunucu çalıştırılır:

```bash
python server/server.py
```

Sunucu varsayılan olarak UDP üzerinden `9000` portunu dinler.

---

### 2. Test Dosyalarını Oluşturma

Test amaçlı farklı boyutlarda dosyalar oluşturmak için:

```bash
python log.py
```

Bu komut `test_dosyalari/` klasörü altında örnek test dosyaları oluşturur:

| Dosya | Yaklaşık Boyut | Amaç |
|---|---:|---|
| `test1.txt` | 10 KB | Küçük dosya aktarımı |
| `test2.txt` | 500 KB | Orta boy dosya aktarımı |
| `test3.txt` | 5 MB | Büyük dosya aktarımı |
| `test4.txt` | 10 MB | Daha büyük dosya aktarımı |

Aynı script ayrıca örnek `log_template.json` ve `log_template.csv` dosyalarını da üretir.

---

### 3. İstemciyi Çalıştırma

İkinci terminalde istemci çalıştırılır:

```bash
python client/client.py --file test_dosyalari/test3.txt
```

Örnek parametreli kullanım:

```bash
python client/client.py --scenario manual-test --file test_dosyalari/test3.txt --packet-size 1024 --timeout 0.5 --loss-rate 0.0
```

Yapay paket kaybı test örneği:

```bash
python client/client.py --scenario loss-10 --file test_dosyalari/test3.txt --packet-size 1024 --timeout 0.5 --loss-rate 0.10
```

---

## İstemci Parametreleri

| Parametre | Varsayılan | Açıklama |
|---|---:|---|
| `--file` | `test_dosyalari/test4.txt` | Gönderilecek dosya yolu |
| `--host` | `127.0.0.1` | Sunucu IP adresi |
| `--port` | `9000` | Sunucu portu |
| `--packet-size` | `1024` | Paket boyutu, byte cinsinden |
| `--timeout` | `0.5` | ACK bekleme süresi, saniye cinsinden |
| `--max-retries` | `5` | Bir paket için maksimum tekrar gönderim sayısı |
| `--loss-rate` | `0.0` | Yapay paket kaybı oranı. Örn: `0.10` = %10 |
| `--scenario` | `manual-test` | Deney senaryosu adı |

---

## Uygulanan Protokol

### DATA Paketi

Client tarafında dosya parçalara ayrılır ve her parça UDP paketi olarak gönderilir.

```text
DATA|sequence_number|total_packets|file_name|payload
```

| Alan | Açıklama |
|---|---|
| `DATA` | Paketin veri paketi olduğunu belirtir |
| `sequence_number` | Paketin sıra numarası |
| `total_packets` | Dosyanın toplam kaç pakete bölündüğü |
| `file_name` | Alıcı tarafta kaydedilecek dosya adı |
| `payload` | Dosyanın ilgili byte parçası |

### ACK Paketi

Sunucu başarılı aldığı her paket için istemciye ACK döndürür.

```text
ACK|sequence_number
```

İstemci beklediği ACK değerini kontrol eder. Yanlış ACK alınırsa veya ACK gelmezse paket yeniden gönderilir.

### FIN Paketi

Tüm veri paketleri başarıyla gönderildikten sonra istemci aktarımı bitirmek için FIN mesajı gönderir.

```text
FIN|file_name|sha256_hash
```

Bu mesajla birlikte dosyanın SHA-256 hash değeri de sunucuya gönderilir. Böylece aktarım sonunda dosya bütünlüğü kontrol edilebilir.

---

## Uygulanan Güvenilirlik Mekanizmaları

| Mekanizma | Projedeki Durum |
|---|---|
| Sequence Number | Her DATA paketi sıra numarası ile gönderildi |
| ACK Kontrolü | Her paket için `ACK|sequence_number` yanıtı beklendi |
| Timeout | ACK gelmezse timeout oluştu |
| Retransmission | Timeout veya hatalı ACK durumunda paket tekrar gönderildi |
| Max Retry | Paket için maksimum tekrar sayısı sınırlandı |
| Yapay Paket Kaybı | `--loss-rate` parametresi ile test edildi |
| Hash Kontrolü | Aktarım sonunda SHA-256 hash değeri FIN mesajına eklendi |
| Loglama | START, SEND, ACK, TIMEOUT, FAILED, FIN ve END olayları CSV olarak kaydedildi |

---

## Loglama

İstemci tarafında tüm aktarım olayları `logs/client_log.csv` dosyasına kaydedilir.

CSV kolonları:

```text
timestamp,scenario,event_type,packet_no,status,rtt_ms,retry_count,message
```

Kayıt altına alınan olay türleri:

| Olay | Açıklama |
|---|---|
| `START` | Aktarım başlangıcı ve deney parametreleri |
| `SEND` | Paket gönderimi veya simüle edilmiş paket kaybı |
| `ACK` | ACK alımı ve RTT ölçümü |
| `TIMEOUT` | ACK gelmediği için tekrar gönderim gerektiren durum |
| `FAILED` | Maksimum tekrar sayısı aşıldığında aktarımın başarısız olması |
| `FIN` | Dosya aktarımının bitiş mesajı |
| `END` | Aktarımın tamamlanması ve özet bilgiler |

Örnek log satırı:

```text
2026-06-08 17:16:06.827,manual-test,START,-,SUCCESS,-,-,"file=test3.txt, size=5120000, packet_size=1024, timeout=0.5, max_retries=5, loss_rate=0.0, sha256=..."
```

---

## Performans Analizi

Aktarım tamamlandıktan sonra log dosyası üzerinden analiz yapılır:

```bash
python analysis/analyzer.py
```

Analiz scripti `logs/client_log.csv` dosyasını okuyarak aşağıdaki metrikleri hesaplar:

| Metrik | Açıklama |
|---|---|
| `send_count` | Gönderim denemesi sayısı |
| `ack_count` | Alınan ACK sayısı |
| `timeout_count` | Timeout sayısı |
| `failed_count` | Başarısız paket sayısı |
| `fin_count` | FIN gönderim sayısı |
| `simulated_loss_count` | Simüle edilen paket kaybı sayısı |
| `retransmission_count` | Yeniden gönderim sayısı |
| `completion_time_seconds` | Aktarım tamamlanma süresi |
| `average_rtt_ms` | Ortalama RTT değeri |
| `success_rate_percent` | ACK başarısı oranı |
| `packet_loss_rate_percent` | Paket kaybı oranı |
| `retransmission_rate_percent` | Yeniden gönderim oranı |
| `throughput_bytes_per_sec` | Saniyede gönderilen toplam veri miktarı |
| `goodput_bytes_per_sec` | Saniyede başarıyla iletilen faydalı veri miktarı |

Analiz sonucunda `analysis/results/` altında şu dosyalar üretilir:

| Çıktı | Açıklama |
|---|---|
| `metrics_summary.csv` | Metriklerin özet tablo hali |
| `event_counts.csv` | Olay türlerine göre sayımlar |
| `rtt_values.csv` | Paket bazlı RTT değerleri |
| `event_counts.png` | Olay sayıları grafiği |
| `rtt_per_packet.png` | Paketlere göre RTT grafiği |

---

## Test Edilen Senaryolar

Projede farklı ağ ve aktarım koşullarını gözlemlemek için aşağıdaki senaryolar uygulanabilir hale getirilmiştir:

| Senaryo | Örnek Kullanım | Amaç |
|---|---|---|
| Manuel test | `--scenario manual-test` | Varsayılan aktarımın doğru çalıştığını görmek |
| Dosya boyutu testi | `test1.txt`, `test2.txt`, `test3.txt`, `test4.txt` | Dosya boyutunun süre ve paket sayısına etkisini görmek |
| Paket boyutu testi | `--packet-size 512`, `--packet-size 1024`, `--packet-size 2048` | Paket boyutunun performansa etkisini karşılaştırmak |
| Timeout testi | `--timeout 0.1`, `--timeout 0.5`, `--timeout 1.0` | ACK bekleme süresinin retransmission davranışına etkisini gözlemlemek |
| Kayıp oranı testi | `--loss-rate 0.05`, `--loss-rate 0.10`, `--loss-rate 0.20` | Paket kaybında sistemin dayanıklılığını test etmek |

---

## Örnek Test Sonucu

Yüklenen örnek `client_log.csv` dosyasındaki manuel testlerde aşağıdaki sonuçlar gözlemlenmiştir:

| Değer | Sonuç |
|---|---:|
| Test edilen senaryo | `manual-test` |
| Örnek dosya | `test4.txt` |
| Dosya boyutu | 10.485.760 byte |
| Paket boyutu | 1024 byte |
| Gönderilen paket sayısı | 10.240 |
| Simüle edilen kayıp | 0 |
| Timeout | 0 |
| Retransmission | 0 |
| Tamamlanma süresi | 7.783 saniye |

Bu sonuç, kayıpsız yerel test ortamında dosya aktarımının başarıyla tamamlandığını göstermektedir.

---

## Grup Bilgileri

- Esma Bilen | 23360859035
- Yağmur Eraslan | 23360859083

---

## Lisans

Bu proje, Bursa Teknik Üniversitesi Bilgisayar Ağları dersi kapsamında eğitim amaçlı geliştirilmiştir.

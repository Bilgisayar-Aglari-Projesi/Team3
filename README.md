# NetProbe

**UDP Tabanlı Güvenilir Dosya Aktarımı, Trafik İzleme ve Ağ Performans Analiz Platformu**

> Bursa Teknik Üniversitesi — Bilgisayar Mühendisliği Bölümü  
> Bilgisayar Ağları Dersi Dönem Projesi

---

## Proje Hakkında

NetProbe, UDP protokolü üzerine uygulama katmanında güvenilir dosya aktarım mekanizması inşa edecek, aktarım sürecini izleyecek ve ağ performans metriklerini analiz edecek bütünleşik bir platform olarak geliştirilecektir.

UDP'nin doğasında bulunmayan güvenilirlik özellikleri (sequence number, ACK, timeout, retransmission) bu projede sıfırdan tasarlanacak ve uygulanacaktır.

---

## Proje Yapısı

```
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
│   └── plot.py             
│
├── logs/                   
├── received/               
│
├── config.py               
├── requirements.txt
└── README.md
```

---

## Kurulum

### Gereksinimler

- Python 3.8+
- pip

### Bağımlılıkları Yükle

```bash
pip install -r requirements.txt
```

`requirements.txt` içeriği:
```
matplotlib
pandas
```

> Temel socket ve threading modülleri Python standart kütüphanesinde yer aldığından ayrıca kurulum gerektirmez.

---

## Kullanım

### 1. Sunucuyu Başlat

```bash
python server/server.py
```

Sunucu varsayılan olarak `0.0.0.0:9000` adresini dinleyecektir. Port ve diğer parametreler `config.py` üzerinden değiştirilebilecektir.

### 2. İstemciyi Çalıştır

```bash
python client/client.py --file <dosya_yolu>
```

**Örnek:**
```bash
python client/client.py --file test_files/ornek.pdf
```

**Opsiyonel parametreler:**

| Parametre       |  Varsayılan  | Açıklama  
|---|---|---|
| `--host`        |  `127.0.0.1` | Sunucu IP adresi  
| `--port`        |  `9000`      | Sunucu portu  
| `--packet-size` |  `1024`      | Paket boyutu (byte)  
| `--timeout`     |  `0.5`       | Timeout süresi (saniye)  
| `--max-retries` |  `5`         | Maksimum yeniden gönderim sayısı  
| `--loss-rate`   |  `0.0`       | Yapay paket kaybı oranı (0.0–1.0)  

### 3. Performans Analizi

```bash
python analysis/analyzer.py --log logs/transfer_<timestamp>.csv
python analysis/plot.py --log logs/transfer_<timestamp>.csv
```

---

## Yapılandırma

`config.py` dosyası üzerinden tüm sistem parametreleri merkezi olarak yönetilebilecektir:

```python
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 9000
PACKET_SIZE = 1024       
TIMEOUT     = 0.5        
MAX_RETRIES = 5          
LOSS_RATE   = 0.0        
```

---

## Protokol Tasarımı

### Veri Paketi

| Alan | Açıklama |
|---|---|
| `packet_type` | Paket türü (DATA / ACK / FIN) |
| `sequence_number` | Paket sıra numarası |
| `total_packets` | Toplam paket sayısı |
| `payload_length` | Veri uzunluğu (byte) |
| `checksum` | MD5 / CRC32 bütünlük değeri |
| `payload` | Asıl veri |

### ACK Paketi

| Alan | Açıklama |
|---|---|
| `packet_type` | ACK |
| `ack_number` | Onaylanan paket numarası |
| `checksum` | Bütünlük değeri |

### Güvenilirlik Mekanizmaları

- **Sequence Number:** Her paket benzersiz sıra numarasıyla etiketlenecektir.
- **ACK:** Alıcı, her başarılı paketin karşılığında ACK gönderecektir.
- **Timeout & Retransmission:** Belirlenen süre içinde ACK alınamazsa paket yeniden gönderilecektir (maks. 5 deneme).
- **Duplicate Handling:** Tekrar eden paketler fark edilecek, dosyaya yazılmayacak; ACK tekrar gönderilecektir.
- **Bütünlük Kontrolü:** Aktarım sonunda hash karşılaştırması (MD5) yapılacaktır.

---

## Performans Metrikleri

Her aktarım sonunda aşağıdaki metrikler hesaplanacak ve log dosyasına kaydedilecektir:

| Metrik | Açıklama |
|---|---|
| **Throughput** | Birim zamanda iletilen toplam veri (KB/s) |
| **Goodput** | Birim zamanda başarıyla alınan faydalı veri (KB/s) |
| **Packet Loss Rate** | Kayıp paket oranı (%) |
| **Retransmission Rate** | Yeniden gönderim oranı (%) |
| **Completion Time** | Toplam aktarım süresi (s) |
| **Ortalama RTT** | Ortalama paket gidiş-dönüş gecikmesi (ms) |

---

## Deney Senaryoları

Proje kapsamında aşağıdaki senaryoların test edilmesi planlanmaktadır:

| No | Senaryo | Amaç |
|---|---|---|
| 1 | Paket boyutu (256 / 512 / 1024 / 4096 B) | Throughput ve tamamlanma süresine etkisi |
| 2 | Timeout değeri (0.1 / 0.5 / 1.0 / 2.0 s) | Gereksiz retransmission ve gecikme etkisi |
| 3 | Kayıp oranı (%0 / %5 / %10 / %20) | Sistem davranışı ve dayanıklılık analizi |
| 4 | Dosya boyutu (1 MB / 10 MB / 50 MB / 100 MB) | Ölçeklenebilirlik ve verimlilik karşılaştırması |

---

## Log Formatı

Her aktarım için `logs/` dizininde CSV formatında olay kaydı oluşturulacaktır:

```
timestamp,  event_type,    packet_no,     status, rtt_ms
2025-01-01  10:00:00.123,  SEND,    42,   SUCCESS, —
2025-01-01  10:00:00.456,  ACK,     42,   RECEIVED, 12.4
2025-01-01  10:00:01.001,  TIMEOUT, 43,   RETRY,   —
```

---

## Grup Bilgileri

- Esma Bilen      | 23360859035
- Yağmur Eraslan  | 23360859083

---

## Lisans

Bu proje, Bursa Teknik Üniversitesi Bilgisayar Ağları dersi kapsamında eğitim amaçlı geliştirilecektir.
import json
import csv
from datetime import datetime

test_file_sizes = {
    'test1.txt':1024,       
    'test2.txt':51200,       
    'test3.txt':512000,      
    'test4.txt':1048576  
}

for filename, size in test_file_sizes.items():
    with open(f'test_dosyalari/{filename}', 'w') as f:
        f.write('ESMAYAGMUR' * size)

print("Farklı boyutlarda test dosyaları oluşturuldu: test_dosyalari/")


json_log = []
for i in range(1, 6):  #deneme için
    json_log.append({
        "packet_id": i,
        "send_time": datetime.now().isoformat(),
        "ack_received": False,
        "timeout_count": 0,
        "retransmissions": 0
    })


with open('log_template.json', 'w') as f:
    json.dump(json_log, f, indent=4)

print("JSON log şablonu oluşturuldu: log_template.json")


csv_filename = 'log_template.csv'
with open(csv_filename, 'w', newline='') as csvfile:
    fieldnames = ['packet_id', 'send_time', 'ack_received', 'timeout_count', 'retransmissions']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    for i in range(1, 6):#deneme için
        writer.writerow({
            'packet_id': i,
            'send_time': datetime.now().isoformat(),
            'ack_received': False,
            'timeout_count': 0,
            'retransmissions': 0
        })

print("CSV log şablonu oluşturuldu: log_template.csv")

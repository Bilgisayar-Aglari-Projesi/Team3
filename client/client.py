import socket
import os
import csv
import time
from datetime import datetime

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9000
PACKET_SIZE = 1024

TIMEOUT = 0.5
MAX_RETRIES = 5

FILE_PATH = "test_files/test.txt"

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "client_log.csv")

os.makedirs(LOG_DIR, exist_ok=True)


def log_event(event_type, packet_no="-", status="-", rtt_ms="-", retry_count="-", message="-"):
    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as log_file:
        writer = csv.writer(log_file)

        if not file_exists:
            writer.writerow([
                "timestamp",
                "event_type",
                "packet_no",
                "status",
                "rtt_ms",
                "retry_count",
                "message"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            event_type,
            packet_no,
            status,
            rtt_ms,
            retry_count,
            message
        ])


client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_socket.settimeout(TIMEOUT)

with open(FILE_PATH, "rb") as file:
    file_data = file.read()

total_packets = (len(file_data) + PACKET_SIZE - 1) // PACKET_SIZE
file_name = os.path.basename(FILE_PATH)

print(f"Dosya gönderiliyor: {file_name}")
print(f"Toplam paket sayısı: {total_packets}")

log_event("START", "-", "SUCCESS", "-", "-", f"Sending file: {file_name}")

for sequence_number in range(total_packets):
    start = sequence_number * PACKET_SIZE
    end = start + PACKET_SIZE
    payload = file_data[start:end]

    packet_type = "DATA"
    header = f"{packet_type}|{sequence_number}|{total_packets}|{file_name}|".encode("utf-8")
    packet = header + payload

    ack_received = False
    retry_count = 0

    while not ack_received and retry_count <= MAX_RETRIES:
        send_time = time.time()

        client_socket.sendto(packet, (SERVER_HOST, SERVER_PORT))
        log_event("SEND", sequence_number, "SENT", "-", retry_count, f"Attempt {retry_count + 1}")

        try:
            ack_data, _ = client_socket.recvfrom(1024)
            rtt_ms = round((time.time() - send_time) * 1000, 3)

            ack_message = ack_data.decode("utf-8")
            expected_ack = f"ACK|{sequence_number}"

            if ack_message == expected_ack:
                print(f"Paket gönderildi: sequence_number={sequence_number}, doğru ACK alındı={ack_message}")
                log_event("ACK", sequence_number, "RECEIVED", rtt_ms, retry_count, ack_message)
                ack_received = True
            else:
                print(f"Yanlış ACK alındı. Beklenen={expected_ack}, Gelen={ack_message}")
                log_event("ACK", sequence_number, "WRONG_ACK", rtt_ms, retry_count, ack_message)
                retry_count += 1

        except socket.timeout:
            print(f"Timeout: sequence_number={sequence_number}, paket tekrar gönderilecek.")
            log_event("TIMEOUT", sequence_number, "RETRY", "-", retry_count, "ACK gelmedi")
            retry_count += 1

    if not ack_received:
        print(f"Hata: sequence_number={sequence_number} maksimum yeniden gönderim sayısını aştı.")
        log_event("FAILED", sequence_number, "MAX_RETRIES_EXCEEDED", "-", retry_count, "Transfer aborted")
        client_socket.close()
        exit(1)

finish_message = f"FIN|{file_name}".encode("utf-8")
client_socket.sendto(finish_message, (SERVER_HOST, SERVER_PORT))

log_event("FIN", "-", "SENT", "-", "-", "FIN packet sent")
print("Dosya gönderimi tamamlandı.")

client_socket.close()
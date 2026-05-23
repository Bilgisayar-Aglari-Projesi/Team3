import socket
import os
import csv
from datetime import datetime

HOST = "0.0.0.0"
PORT = 9000
RECEIVED_DIR = "received"
LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "server_log.csv")

os.makedirs(RECEIVED_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)


def log_event(event_type, packet_no="-", status="-", message="-"):
    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as log_file:
        writer = csv.writer(log_file)

        if not file_exists:
            writer.writerow(["timestamp", "event_type", "packet_no", "status", "message"])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            event_type,
            packet_no,
            status,
            message
        ])


server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print(f"UDP sunucusu dinleniyor: {HOST}:{PORT}")
log_event("SERVER_START", "-", "SUCCESS", f"Listening on {HOST}:{PORT}")

received_packets = {}
file_name = None
total_packets = 0

while True:
    data, client_address = server_socket.recvfrom(4096)

    try:
        if data.startswith(b"FIN|"):
            parts = data.decode("utf-8").split("|")

            if len(parts) < 2:
                log_event("FIN", "-", "ERROR", "Malformed FIN packet")
                continue

            fin_file_name = parts[1]

            if file_name is None:
                file_name = fin_file_name

            missing_packets = [
                seq for seq in range(total_packets)
                if seq not in received_packets
            ]

            if missing_packets:
                message = f"Eksik paketler var: {missing_packets}"
                print(message)
                log_event("FIN", "-", "ERROR", message)

                nack_message = "NACK|MISSING_PACKETS"
                server_socket.sendto(nack_message.encode("utf-8"), client_address)
                continue

            received_file_path = os.path.join(RECEIVED_DIR, f"received_{file_name}")

            with open(received_file_path, "wb") as output_file:
                for sequence_number in range(total_packets):
                    output_file.write(received_packets[sequence_number])

            print(f"Dosya başarıyla oluşturuldu: {received_file_path}")
            log_event("FIN", "-", "SUCCESS", f"File created: {received_file_path}")

            server_socket.sendto(b"ACK|FIN", client_address)

            received_packets.clear()
            file_name = None
            total_packets = 0
            continue

        parts = data.split(b"|", 4)

        if len(parts) != 5:
            print("Hatalı paket formatı alındı.")
            log_event("RECEIVE", "-", "ERROR", "Malformed DATA packet")
            continue

        packet_type = parts[0].decode("utf-8")
        sequence_number = int(parts[1].decode("utf-8"))
        total_packets = int(parts[2].decode("utf-8"))
        file_name = parts[3].decode("utf-8")
        payload = parts[4]

        if packet_type != "DATA":
            log_event("RECEIVE", sequence_number, "ERROR", f"Unknown packet type: {packet_type}")
            continue

        if sequence_number < 0 or sequence_number >= total_packets:
            log_event("RECEIVE", sequence_number, "ERROR", "Invalid sequence number")
            continue

        if sequence_number not in received_packets:
            received_packets[sequence_number] = payload
            print(f"Paket alındı: {sequence_number + 1}/{total_packets}")
            log_event("RECEIVE", sequence_number, "SUCCESS", "Packet received")
        else:
            print(f"Tekrarlanan paket, tekrar ACK gönderiliyor: {sequence_number}")
            log_event("DUPLICATE", sequence_number, "IGNORED", "Duplicate packet received")

        ack_message = f"ACK|{sequence_number}"
        server_socket.sendto(ack_message.encode("utf-8"), client_address)
        log_event("ACK", sequence_number, "SENT", ack_message)

    except Exception as error:
        print(f"Hata: {error}")
        log_event("ERROR", "-", "FAILED", str(error))
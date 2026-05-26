import socket
import os
import hashlib

HOST = "0.0.0.0"
PORT = 9000
RECEIVED_DIR = "received"

os.makedirs(RECEIVED_DIR, exist_ok=True)


def calculate_file_hash(file_path):
    """Verilen dosyanın SHA-256 hash değerini hesaplar."""
    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()


server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print(f"UDP sunucusu dinleniyor: {HOST}:{PORT}")

received_packets = {}
file_name = None
total_packets = 0

while True:
    data, client_address = server_socket.recvfrom(65535)

    if data.startswith(b"FIN|"):
        parts = data.decode("utf-8").split("|")

        packet_type = parts[0]
        finished_file_name = parts[1]
        expected_file_hash = parts[2] if len(parts) > 2 else None

        if packet_type == "FIN":
            received_file_path = os.path.join(RECEIVED_DIR, f"received_{finished_file_name}")

            missing_packets = [
                sequence_number
                for sequence_number in range(total_packets)
                if sequence_number not in received_packets
            ]

            if missing_packets:
                print(f"Hata: Eksik paket var. Dosya oluşturulmadı. Eksik paketler: {missing_packets}")
                continue

            with open(received_file_path, "wb") as output_file:
                for sequence_number in range(total_packets):
                    output_file.write(received_packets[sequence_number])

            print(f"Dosya başarıyla oluşturuldu: {received_file_path}")

            if expected_file_hash:
                received_file_hash = calculate_file_hash(received_file_path)
                print(f"Beklenen SHA-256: {expected_file_hash}")
                print(f"Alınan dosya SHA-256: {received_file_hash}")

                if received_file_hash == expected_file_hash:
                    print("Hash doğrulaması başarılı: Dosya bütünlüğü korundu.")
                else:
                    print("Hash doğrulaması başarısız: Dosya bütünlüğü bozulmuş olabilir.")
            else:
                print("Hash doğrulaması yapılmadı: FIN paketinde hash bilgisi bulunamadı.")

            received_packets.clear()
            file_name = None
            total_packets = 0

        continue

    parts = data.split(b"|", 4)

    packet_type = parts[0].decode("utf-8")
    sequence_number = int(parts[1].decode("utf-8"))
    total_packets = int(parts[2].decode("utf-8"))
    file_name = parts[3].decode("utf-8")
    payload = parts[4]

    if packet_type == "DATA":
        if sequence_number not in received_packets:
            received_packets[sequence_number] = payload
            print(f"Paket alındı: sequence_number={sequence_number}, sıra={sequence_number + 1}/{total_packets}")
        else:
            print(f"Tekrarlanan paket yok sayıldı: sequence_number={sequence_number}")

        ack_message = f"ACK|{sequence_number}"
        server_socket.sendto(ack_message.encode("utf-8"), client_address)
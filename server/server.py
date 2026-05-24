import socket
import os

HOST = "0.0.0.0"
PORT = 9000
RECEIVED_DIR = "received"

os.makedirs(RECEIVED_DIR, exist_ok=True)

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print(f"UDP sunucusu dinleniyor: {HOST}:{PORT}")

received_packets = {}
file_name = None
total_packets = 0

while True:
    data, client_address = server_socket.recvfrom(65535)

    # FIN paketi: aktarımın bittiğini belirtir
    if data.startswith(b"FIN|"):
        parts = data.decode("utf-8").split("|")

        packet_type = parts[0]
        finished_file_name = parts[1]

        if packet_type == "FIN":
            received_file_path = os.path.join(RECEIVED_DIR, f"received_{finished_file_name}")

            with open(received_file_path, "wb") as output_file:
                for sequence_number in range(total_packets):
                    output_file.write(received_packets[sequence_number])

            print(f"Dosya başarıyla oluşturuldu: {received_file_path}")

            received_packets.clear()
            file_name = None
            total_packets = 0

        continue

    # DATA paketi formatı:
    # DATA|sequence_number|total_packets|file_name|payload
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

        # Temel ACK mekanizması
        ack_message = f"ACK|{sequence_number}"
        server_socket.sendto(ack_message.encode("utf-8"), client_address)
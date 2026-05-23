import socket
import os

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9000
PACKET_SIZE = 1024

FILE_PATH = "test_files/test.txt"

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

with open(FILE_PATH, "rb") as file:
    file_data = file.read()

total_packets = (len(file_data) + PACKET_SIZE - 1) // PACKET_SIZE
file_name = os.path.basename(FILE_PATH)

print(f"Dosya gönderiliyor: {file_name}")
print(f"Toplam paket sayısı: {total_packets}")

for sequence_number in range(total_packets):
    start = sequence_number * PACKET_SIZE
    end = start + PACKET_SIZE
    payload = file_data[start:end]

    # DATA paketi:
    # DATA|sequence_number|total_packets|file_name|payload
    packet_type = "DATA"
    header = f"{packet_type}|{sequence_number}|{total_packets}|{file_name}|".encode("utf-8")
    packet = header + payload

    client_socket.sendto(packet, (SERVER_HOST, SERVER_PORT))

    ack_data, _ = client_socket.recvfrom(1024)
    ack_message = ack_data.decode("utf-8")

    print(f"Paket gönderildi: sequence_number={sequence_number}, alınan ACK={ack_message}")

finish_message = f"FIN|{file_name}".encode("utf-8")
client_socket.sendto(finish_message, (SERVER_HOST, SERVER_PORT))

print("Dosya gönderimi tamamlandı.")

client_socket.close()
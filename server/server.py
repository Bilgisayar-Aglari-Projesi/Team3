import socket

HOST = "0.0.0.0"
PORT = 9000

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print(f"UDP sunucusu dinleniyor: {HOST}:{PORT}")

while True:
    data, client_address = server_socket.recvfrom(1024)
    message = data.decode("utf-8")

    print(f"{client_address} adresinden mesaj alındı: {message}")

    response = "Sunucu tarafından mesaj alındı."
    server_socket.sendto(response.encode("utf-8"), client_address)
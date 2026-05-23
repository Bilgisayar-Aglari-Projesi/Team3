import socket

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9000

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

message = "UDP alıcısından selam"
client_socket.sendto(message.encode("utf-8"), (SERVER_HOST, SERVER_PORT))

data, server_address = client_socket.recvfrom(1024)
print(f"Received from server: {data.decode('utf-8')}")

client_socket.close()
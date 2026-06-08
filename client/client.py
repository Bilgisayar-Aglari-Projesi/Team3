import socket
import os
import csv
import time
import argparse
import random
import hashlib
from datetime import datetime

DEFAULT_SERVER_HOST = "127.0.0.1"
DEFAULT_SERVER_PORT = 9000
DEFAULT_PACKET_SIZE = 1024
DEFAULT_TIMEOUT = 0.5
DEFAULT_MAX_RETRIES = 5
DEFAULT_FILE_PATH = "test_dosyalari/test4.txt"
DEFAULT_LOSS_RATE = 0.0
DEFAULT_SCENARIO = "manual-test"

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "client_log.csv")

os.makedirs(LOG_DIR, exist_ok=True)


def log_event(
    scenario,
    event_type,
    packet_no="-",
    status="-",
    rtt_ms="-",
    retry_count="-",
    message="-"
):
    file_exists = os.path.exists(LOG_FILE)

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as log_file:
        writer = csv.writer(log_file)

        if not file_exists:
            writer.writerow([
                "timestamp",
                "scenario",
                "event_type",
                "packet_no",
                "status",
                "rtt_ms",
                "retry_count",
                "message"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
            scenario,
            event_type,
            packet_no,
            status,
            rtt_ms,
            retry_count,
            message
        ])


def calculate_sha256_hash(file_data):
    """Dosya verisinin SHA-256 hash değerini hesaplar."""
    return hashlib.sha256(file_data).hexdigest()


def parse_args():
    parser = argparse.ArgumentParser(description="UDP dosya aktarım istemcisi")

    parser.add_argument("--file", default=DEFAULT_FILE_PATH, help="Gönderilecek dosya yolu")
    parser.add_argument("--host", default=DEFAULT_SERVER_HOST, help="Sunucu IP adresi")
    parser.add_argument("--port", type=int, default=DEFAULT_SERVER_PORT, help="Sunucu portu")
    parser.add_argument("--packet-size", type=int, default=DEFAULT_PACKET_SIZE, help="Paket boyutu byte cinsinden")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="Timeout süresi saniye cinsinden")
    parser.add_argument("--max-retries", type=int, default=DEFAULT_MAX_RETRIES, help="Maksimum yeniden gönderim sayısı")
    parser.add_argument("--loss-rate", type=float, default=DEFAULT_LOSS_RATE, help="Yapay paket kaybı oranı. Örn: 0.1 = yüzde 10")
    parser.add_argument("--scenario", default=DEFAULT_SCENARIO, help="Çalıştırılan deney senaryosunun adı")

    return parser.parse_args()


def should_print_progress(sequence_number, total_packets):
    """
    Terminal çıktısını sade tutmak için her paketi yazdırmaz.
    İlk paket, son paket ve her 100 pakette bir bilgi verir.
    """
    return (
        sequence_number == 0
        or sequence_number == total_packets - 1
        or (sequence_number + 1) % 100 == 0
    )


def main():
    args = parse_args()

    server_host = args.host
    server_port = args.port
    packet_size = args.packet_size
    timeout = args.timeout
    max_retries = args.max_retries
    file_path = args.file
    loss_rate = args.loss_rate
    scenario = args.scenario

    if not os.path.exists(file_path):
        print(f"Hata: Dosya bulunamadı: {file_path}")
        return

    if packet_size <= 0:
        print("Hata: Paket boyutu 0'dan büyük olmalıdır.")
        return

    if timeout <= 0:
        print("Hata: Timeout değeri 0'dan büyük olmalıdır.")
        return

    if max_retries < 0:
        print("Hata: Max retries negatif olamaz.")
        return

    if not 0 <= loss_rate <= 1:
        print("Hata: Loss rate 0 ile 1 arasında olmalıdır.")
        return

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_socket.settimeout(timeout)

    try:
        with open(file_path, "rb") as file:
            file_data = file.read()

        total_packets = (len(file_data) + packet_size - 1) // packet_size
        file_name = os.path.basename(file_path)
        file_hash = calculate_sha256_hash(file_data)

        print("=" * 50)
        print("Deney senaryosu:", scenario)
        print("Dosya gönderiliyor:", file_name)
        print("Dosya boyutu:", len(file_data), "byte")
        print("Paket boyutu:", packet_size, "byte")
        print("Timeout:", timeout, "saniye")
        print("Maksimum tekrar:", max_retries)
        print("Toplam paket sayısı:", total_packets)
        print("Yapay kayıp oranı:", loss_rate)
        print("SHA-256 hash:", file_hash)
        print("=" * 50)

        log_event(
            scenario,
            "START",
            "-",
            "SUCCESS",
            "-",
            "-",
            f"file={file_name}, size={len(file_data)}, packet_size={packet_size}, timeout={timeout}, max_retries={max_retries}, loss_rate={loss_rate}, sha256={file_hash}"
        )

        transfer_start_time = time.time()
        sent_packet_count = 0
        simulated_loss_count = 0
        timeout_count = 0
        retransmission_count = 0

        for sequence_number in range(total_packets):
            start = sequence_number * packet_size
            end = start + packet_size
            payload = file_data[start:end]

            header = f"DATA|{sequence_number}|{total_packets}|{file_name}|".encode("utf-8")
            packet = header + payload

            ack_received = False
            retry_count = 0

            while not ack_received and retry_count <= max_retries:
                send_time = time.time()

                if retry_count > 0:
                    retransmission_count += 1

                if random.random() < loss_rate:
                    simulated_loss_count += 1

                    if should_print_progress(sequence_number, total_packets):
                        print(
                            f"Yapay kayıp: paket={sequence_number + 1}/{total_packets}, "
                            f"attempt={retry_count + 1}"
                        )

                    log_event(
                        scenario,
                        "SEND",
                        sequence_number,
                        "SIMULATED_LOSS",
                        "-",
                        retry_count,
                        f"Attempt {retry_count + 1}"
                    )
                else:
                    client_socket.sendto(packet, (server_host, server_port))
                    sent_packet_count += 1

                    log_event(
                        scenario,
                        "SEND",
                        sequence_number,
                        "SENT",
                        "-",
                        retry_count,
                        f"Attempt {retry_count + 1}"
                    )

                try:
                    ack_data, _ = client_socket.recvfrom(1024)
                    rtt_ms = round((time.time() - send_time) * 1000, 3)

                    ack_message = ack_data.decode("utf-8")
                    expected_ack = f"ACK|{sequence_number}"

                    if ack_message == expected_ack:
                        if should_print_progress(sequence_number, total_packets):
                            print(
                                f"Paket gönderildi: {sequence_number + 1}/{total_packets}, "
                                f"ACK={ack_message}"
                            )

                        log_event(
                            scenario,
                            "ACK",
                            sequence_number,
                            "RECEIVED",
                            rtt_ms,
                            retry_count,
                            ack_message
                        )

                        ack_received = True
                    else:
                        print(f"Yanlış ACK alındı. Beklenen={expected_ack}, Gelen={ack_message}")

                        log_event(
                            scenario,
                            "ACK",
                            sequence_number,
                            "WRONG_ACK",
                            rtt_ms,
                            retry_count,
                            ack_message
                        )

                        retry_count += 1

                except socket.timeout:
                    timeout_count += 1

                    if should_print_progress(sequence_number, total_packets):
                        print(
                            f"Timeout: paket={sequence_number + 1}/{total_packets}, "
                            "paket tekrar gönderilecek."
                        )

                    log_event(
                        scenario,
                        "TIMEOUT",
                        sequence_number,
                        "RETRY",
                        "-",
                        retry_count,
                        "ACK gelmedi"
                    )

                    retry_count += 1

            if not ack_received:
                print(f"Hata: sequence_number={sequence_number} maksimum yeniden gönderim sayısını aştı.")

                log_event(
                    scenario,
                    "FAILED",
                    sequence_number,
                    "MAX_RETRIES_EXCEEDED",
                    "-",
                    retry_count,
                    "Transfer aborted"
                )

                return

        finish_message = f"FIN|{file_name}|{file_hash}".encode("utf-8")
        client_socket.sendto(finish_message, (server_host, server_port))

        transfer_end_time = time.time()
        total_time = round(transfer_end_time - transfer_start_time, 3)

        log_event(scenario, "FIN", "-", "SENT", "-", "-", f"FIN packet sent, sha256={file_hash}")
        log_event(
            scenario,
            "END",
            "-",
            "SUCCESS",
            "-",
            "-",
            f"Transfer completed in {total_time} seconds, sent_packets={sent_packet_count}, simulated_losses={simulated_loss_count}, timeouts={timeout_count}, retransmissions={retransmission_count}"
        )

        print("=" * 50)
        print("Dosya gönderimi tamamlandı.")
        print("Deney senaryosu:", scenario)
        print("Toplam süre:", total_time, "saniye")
        print("Gönderilen paket sayısı:", sent_packet_count)
        print("Yapay kayıp sayısı:", simulated_loss_count)
        print("Timeout sayısı:", timeout_count)
        print("Yeniden gönderim sayısı:", retransmission_count)
        print("Gönderilen dosya SHA-256:", file_hash)
        print("=" * 50)

    finally:
        client_socket.close()


if __name__ == "__main__":
    main()
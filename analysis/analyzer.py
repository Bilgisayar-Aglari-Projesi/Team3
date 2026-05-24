import csv
import os
import matplotlib.pyplot as plt

LOG_FILE = "logs/client_log.csv"
RESULT_DIR = "analysis/results"

os.makedirs(RESULT_DIR, exist_ok=True)


def read_client_log():
    if not os.path.exists(LOG_FILE):
        print(f"Log dosyası bulunamadı: {LOG_FILE}")
        return []

    with open(LOG_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def calculate_metrics(logs):
    send_count = 0
    ack_count = 0
    timeout_count = 0
    failed_count = 0
    fin_count = 0
    retransmission_count = 0
    rtt_values = []

    for row in logs:
        event_type = row.get("event_type", "")
        rtt_ms = row.get("rtt_ms", "-")
        retry_count = row.get("retry_count", "-")

        if event_type == "SEND":
            send_count += 1

            if retry_count not in ["-", ""]:
                retry_value = int(retry_count)
                if retry_value > 0:
                    retransmission_count += 1

        elif event_type == "ACK":
            ack_count += 1

            if rtt_ms not in ["-", ""]:
                rtt_values.append(float(rtt_ms))

        elif event_type == "TIMEOUT":
            timeout_count += 1

        elif event_type == "FAILED":
            failed_count += 1

        elif event_type == "FIN":
            fin_count += 1

    average_rtt = sum(rtt_values) / len(rtt_values) if rtt_values else 0
    success_rate = (ack_count / send_count) * 100 if send_count > 0 else 0
    retransmission_rate = (retransmission_count / send_count) * 100 if send_count > 0 else 0

    return {
        "send_count": send_count,
        "ack_count": ack_count,
        "timeout_count": timeout_count,
        "failed_count": failed_count,
        "fin_count": fin_count,
        "retransmission_count": retransmission_count,
        "average_rtt_ms": round(average_rtt, 3),
        "success_rate_percent": round(success_rate, 2),
        "retransmission_rate_percent": round(retransmission_rate, 2),
    }


def print_metrics(metrics):
    print("=== Client Log Performans Özeti ===")
    print(f"Gönderilen paket sayısı: {metrics['send_count']}")
    print(f"ACK alınan paket sayısı: {metrics['ack_count']}")
    print(f"Timeout sayısı: {metrics['timeout_count']}")
    print(f"Başarısız paket sayısı: {metrics['failed_count']}")
    print(f"FIN gönderim sayısı: {metrics['fin_count']}")
    print(f"Retransmission sayısı: {metrics['retransmission_count']}")
    print(f"Ortalama RTT: {metrics['average_rtt_ms']} ms")
    print(f"Başarı oranı: %{metrics['success_rate_percent']}")
    print(f"Retransmission oranı: %{metrics['retransmission_rate_percent']}")


def save_metrics_summary(metrics):
    output_file = os.path.join(RESULT_DIR, "metrics_summary.csv")

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["metric", "value"])

        for key, value in metrics.items():
            writer.writerow([key, value])

    print(f"Metrik özeti kaydedildi: {output_file}")


def save_event_counts(metrics):
    output_file = os.path.join(RESULT_DIR, "event_counts.csv")

    rows = [
        ["SEND", metrics["send_count"]],
        ["ACK", metrics["ack_count"]],
        ["TIMEOUT", metrics["timeout_count"]],
        ["FAILED", metrics["failed_count"]],
        ["FIN", metrics["fin_count"]],
        ["RETRANSMISSION", metrics["retransmission_count"]],
    ]

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["event_type", "count"])
        writer.writerows(rows)

    print(f"Olay sayıları kaydedildi: {output_file}")


def extract_rtt_values(logs):
    rtt_rows = []

    for row in logs:
        if row.get("event_type") == "ACK" and row.get("rtt_ms") not in ["-", ""]:
            rtt_rows.append([
                row.get("packet_no"),
                float(row.get("rtt_ms"))
            ])

    return rtt_rows


def save_rtt_values(rtt_rows):
    output_file = os.path.join(RESULT_DIR, "rtt_values.csv")

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["packet_no", "rtt_ms"])
        writer.writerows(rtt_rows)

    print(f"RTT değerleri kaydedildi: {output_file}")


def create_event_count_chart(metrics):
    labels = ["SEND", "ACK", "TIMEOUT", "FAILED", "FIN", "RETRANSMISSION"]
    values = [
        metrics["send_count"],
        metrics["ack_count"],
        metrics["timeout_count"],
        metrics["failed_count"],
        metrics["fin_count"],
        metrics["retransmission_count"],
    ]

    plt.figure()
    plt.bar(labels, values)
    plt.title("Client Log Olay Sayıları")
    plt.xlabel("Olay Türü")
    plt.ylabel("Adet")
    plt.xticks(rotation=30)
    plt.tight_layout()

    output_file = os.path.join(RESULT_DIR, "event_counts.png")
    plt.savefig(output_file)
    plt.close()

    print(f"Olay sayıları grafiği kaydedildi: {output_file}")


def create_rtt_chart(rtt_rows):
    if not rtt_rows:
        print("RTT grafiği için ACK/RTT verisi bulunamadı.")
        return

    packet_numbers = [int(row[0]) for row in rtt_rows]
    rtt_values = [row[1] for row in rtt_rows]

    plt.figure()
    plt.plot(packet_numbers, rtt_values, marker="o")
    plt.title("Paket Bazlı RTT Değerleri")
    plt.xlabel("Paket Numarası")
    plt.ylabel("RTT (ms)")
    plt.tight_layout()

    output_file = os.path.join(RESULT_DIR, "rtt_per_packet.png")
    plt.savefig(output_file)
    plt.close()

    print(f"RTT grafiği kaydedildi: {output_file}")


if __name__ == "__main__":
    logs = read_client_log()

    if logs:
        metrics = calculate_metrics(logs)
        rtt_rows = extract_rtt_values(logs)

        print_metrics(metrics)

        save_metrics_summary(metrics)
        save_event_counts(metrics)
        save_rtt_values(rtt_rows)

        create_event_count_chart(metrics)
        create_rtt_chart(rtt_rows)
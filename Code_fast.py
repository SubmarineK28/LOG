import re
from collections import Counter
from datetime import datetime

log_file = r"C:\Users\honor\Desktop\spcd.log.11"

clients = set()
query_counter = Counter()

# Для статистики по словам и времени
total_words = 0
total_queries = 0
total_time = 0.0
max_time = 0.0

# Для вычисления среднего количества запросов в секунду
timestamps = []

with open(log_file, "r", encoding="utf-8") as f:
    for line in f:
        # Клиенты
        ip_match = re.search(r"Incoming Conn\{.*?\} on ([0-9.]+):\d+ accepted", line)
        if ip_match:
            clients.add(ip_match.group(1))

        # Запросы
        query_match = re.search(r"On Conn\{.*?\} new Query\{.*?\} \[\d+\]: (.*)", line)
        if query_match:
            q = query_match.group(1).strip()
            query_counter[q] += 1
            total_words += len(q.split())
            total_queries += 1

        # Время обработки
        time_match = re.search(
            r"End Query\{.*?\} \[\d+\], done, spent \{ .* : .* queue, ([\d.]+) work \}", line
        )
        if time_match:
            t = float(time_match.group(1))
            total_time += t
            if t > max_time:
                max_time = t

        # Временные метки
        t_match = re.search(r"\[(\d{2}\.\d{2}\.\d{2} \d{2}:\d{2}:\d{2})\]", line)
        if t_match:
            timestamps.append(t_match.group(1))

# Результаты
most_common_query = query_counter.most_common(1)[0] if total_queries else ("-", 0)
avg_words = total_words / total_queries if total_queries else 0
avg_time = total_time / total_queries if total_queries else 0

# Среднее количество запросов в секунду
if timestamps:
    fmt = "%y.%m.%d %H:%M:%S"
    t_start = datetime.strptime(timestamps[0], fmt)
    t_end = datetime.strptime(timestamps[-1], fmt)
    total_seconds = (t_end - t_start).total_seconds()
    avg_qps = total_queries / total_seconds if total_seconds > 0 else 0
else:
    avg_qps = 0

print("=== Результаты анализа лога ===")
print("Все клиенты:", clients)
print("Самый популярный запрос:", most_common_query)
print("Среднее количество слов в запросах:", avg_words)
print("Среднее время обработки запроса (ms):", avg_time)
print("Максимальное время обработки запроса (ms):", max_time)
print("Среднее количество запросов в секунду:", avg_qps)

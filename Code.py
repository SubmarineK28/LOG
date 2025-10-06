import re
from collections import Counter
from datetime import datetime

log_file = r"C:\Users\honor\Desktop\spcd.log.11"

# История "bash-операций"
bash_history = []

# 1. Просмотр первых 10 строк лога (head)
bash_history.append(f"head -n 10 {log_file}")

# 2. Поиск всех IP клиентов
bash_history.append(f"grep 'Incoming Conn' {log_file} | awk '{{print $6}}'")

# 3. Поиск всех текстов запросов
bash_history.append(f"grep 'new Query' {log_file} | awk -F': ' '{{print $2}}'")

# 4. Поиск всех времен обработки
bash_history.append(f"grep 'End Query' {log_file} | awk -F'work ' '{{print $1}}'")

clients = set()
queries = []
times = []
timestamps = []

with open(log_file, "r", encoding="utf-8") as f:
    for line in f:
        # IP клиентов
        ip_match = re.search(r"Incoming Conn\{.*?\} on ([0-9.]+):\d+ accepted", line)
        if ip_match:
            clients.add(ip_match.group(1))

        # Текст запроса
        query_match = re.search(r"On Conn\{.*?\} new Query\{.*?\} \[\d+\]: (.*)", line)
        if query_match:
            queries.append(query_match.group(1).strip())

        # Время обработки запроса (work)
        time_match = re.search(
            r"End Query\{.*?\} \[\d+\], done, spent \{ .* : .* queue, ([\d.]+) work \}", line
        )
        if time_match:
            times.append(float(time_match.group(1)))

        # Временная метка
        t_match = re.search(r"\[(\d{2}\.\d{2}\.\d{2} \d{2}:\d{2}:\d{2})\]", line)
        if t_match:
            timestamps.append(t_match.group(1))

# Анализ данных
most_common_query = Counter(queries).most_common(1)[0] if queries else ("-", 0)
avg_words = sum(len(q.split()) for q in queries) / len(queries) if queries else 0
avg_time = sum(times) / len(times) if times else 0
max_time = max(times) if times else 0

# Среднее количество запросов в секунду
if timestamps:
    fmt = "%y.%m.%d %H:%M:%S"
    t_start = datetime.strptime(timestamps[0], fmt)
    t_end = datetime.strptime(timestamps[-1], fmt)
    total_seconds = (t_end - t_start).total_seconds()
    avg_qps = len(queries) / total_seconds if total_seconds > 0 else 0
else:
    avg_qps = 0

# Вывод
print("=== История bash-операций ===")
for cmd in bash_history:
    print(cmd)

print("\n=== Результаты анализа лога ===")
print("Все клиенты:", clients)
print("Самый популярный запрос:", most_common_query)
print("Среднее количество слов в запросах:", avg_words)
print("Среднее время обработки запроса (ms):", avg_time)
print("Максимальное время обработки запроса (ms):", max_time)
print("Среднее количество запросов в секунду:", avg_qps)

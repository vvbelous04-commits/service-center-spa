"""Замер времени отклика API: среднее и 95-й перцентиль.

Запуск из папки backend:  python -m tests.response_time
Запросы выполняются тестовым клиентом Flask к тестовой базе (без учёта сети).
"""
import statistics
import time

from tests.helpers import EMPLOYEE, ApiClient, reset_test_db

REPEATS = 100

REQUESTS = [
    ('GET', '/api/auth/me', None),
    ('GET', '/api/orders', None),
    ('GET', '/api/orders?search=Иванов&status=готов', None),
    ('GET', '/api/orders/1', None),
    ('GET', '/api/clients?search=Кузнецова', None),
    ('GET', '/api/reference', None),
    ('PUT', '/api/orders/1/status', {'status': 'диагностика'}),
]


def percentile_95(values):
    values = sorted(values)
    return values[int(len(values) * 0.95) - 1]


def main():
    reset_test_db()
    api = ApiClient()
    api.login(EMPLOYEE)

    print(f'Повторов каждого запроса: {REPEATS}')
    print(f'{"Запрос":<48}{"среднее, мс":>12}{"95%, мс":>10}')
    for method, url, data in REQUESTS:
        times = []
        for _ in range(REPEATS):
            start = time.perf_counter()
            response = api.request(method, url, data)
            times.append((time.perf_counter() - start) * 1000)
            assert response.status_code == 200, (url, response.status_code)
        print(f'{method + " " + url:<48}{statistics.mean(times):>12.1f}{percentile_95(times):>10.1f}')


if __name__ == '__main__':
    main()

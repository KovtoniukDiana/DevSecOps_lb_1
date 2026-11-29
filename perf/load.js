import http from 'k6/http';
import { check, sleep } from 'k6';

// Вимога варіанта 3: навантажувальний прогін, 50 VU, 1 хв; p95 < 300 мс.
export const options = {
  stages: [
    { duration: '10s', target: 50 },   // розгін до 50 віртуальних користувачів
    { duration: '40s', target: 50 },   // утримання розрахункового навантаження
    { duration: '10s', target: 0 },    // спад
  ],
  thresholds: {
    http_req_duration: ['p(95)<300'],  // вимога: 95 % запитів швидше за 300 мс
    http_req_failed: ['rate<0.01'],    // менше 1 % помилок
  },
};

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8000';

export default function () {
  // різні дані в кожному запиті, щоб не міряти кеш; усі значення допустимі (10…5000 кг)
  const weight = Math.round((10 + Math.random() * 4990) * 10) / 10;
  const body = JSON.stringify({
    species: Math.random() < 0.5 ? 'fire' : 'ice',
    weight_kg: weight,
    age_months: Math.floor(Math.random() * 240),
  });
  const res = http.post(`${BASE}/dose`, body, {
    headers: { 'Content-Type': 'application/json' },
  });
  check(res, {
    'статус 200': (r) => r.status === 200,
    'доза в межах 0…4000 мг': (r) => {
      if (r.status !== 200) return false;
      const d = r.json('dose_mg');
      return d > 0 && d <= 4000;
    },
  });
  sleep(0.5);
}

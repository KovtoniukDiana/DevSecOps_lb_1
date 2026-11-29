import http from 'k6/http';
import { check, sleep } from 'k6';

// Стресовий прогін: ті самі запити, але навантаження зростає понад розрахункове (50 VU).
// Пікове значення і «час на роздуми» можна змінити з командного рядка:
//   k6 run -e PEAK_VU=1000 -e THINK_S=0.2 perf/stress.js
const PEAK = Number(__ENV.PEAK_VU || 600);
const THINK = Number(__ENV.THINK_S || 0.5);

export const options = {
  stages: [
    { duration: '20s', target: Math.round(PEAK / 6) },   // близько 100 VU
    { duration: '20s', target: Math.round(PEAK / 2) },   // близько 300 VU
    { duration: '30s', target: PEAK },                   // розгін до піку
    { duration: '20s', target: PEAK },                   // утримання піку
    { duration: '10s', target: 0 },                      // спад
  ],
  thresholds: {
    http_req_duration: ['p(95)<300'],  // та сама вимога, що й у навантажувальному прогоні
    http_req_failed: ['rate<0.01'],
  },
};

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8000';

export default function () {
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
  sleep(THINK);
}

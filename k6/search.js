import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  scenarios: {
    searches: {
      executor: "constant-arrival-rate",
      rate: 10000,
      timeUnit: "1m",
      duration: "1m",
      preAllocatedVUs: 100,
      maxVUs: 500,
    },
  },
};

const queries = ["distributed systems kafka", "redis cache", "opensearch ranking", "workflow orchestration"];

export default function () {
  const query = queries[__ITER % queries.length];
  const res = http.get(`http://localhost:8101/search?q=${encodeURIComponent(query)}&userId=load-user&page=1&size=10`);
  check(res, { "search ok": (r) => r.status === 200 });
  sleep(1);
}


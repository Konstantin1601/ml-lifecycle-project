# Monitoring summary

## Requests (sample)
- 3 requests: billing, technical, account
- first request latency 910 ms (model cold load)
- next requests 0.0 ms (model cached in memory)

## What we log
- request_id (uuid)
- model version
- predicted label
- latency_ms
- text length
- status

## Quality signal after release
- Track share of requests where user reopens ticket or changes category (manual feedback).
- If accuracy on a fresh labeled sample drops below 0.80 (same threshold as quality gate),
  or share of invalid/empty inputs grows above 10%, we investigate.
- True labels arrive with delay via support agents marking ticket category after resolution.

## Resource and cost
- CPU only, small sklearn model.
- Inference time < 5 ms after warmup.
- No paid API, cost is only local compute.

## Security
- Input limited to 5000 chars, empty input returns 422 without calling the model.
- SQL-like strings and long inputs tested, do not crash the service.
- Logs do not store full raw text, only text length.
- No secrets in code or logs.

## Rollback
- Keep previous image tag (e.g. routing-service:v1) and previous model version in MLflow Registry.
- To rollback: switch MODEL_PATH/VERSION_PATH env to previous artifact or run older image tag,
  restart container, run smoke-test (/health and one /predict).
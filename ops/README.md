# Diagnostics

Run `node ops/probe.mjs http://127.0.0.1:8000 20 /api/health` for API liveness.
Pass the frontend origin without a path for the frontend check. The probe exits
nonzero on timeout, redirect, non-OK status or an invalid health response.
API logs include the rolling p95 over up to 256 requests per route per process.
Stream durations include the entire response. Health latency alone does not
measure model or database performance.

For optional tracing install backend/requirements-tracing.txt in the API environment,
set OTEL_SERVICE_NAME, OTEL_EXPORTER_OTLP_ENDPOINT to a trusted collector,
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf and OTEL_METRICS_EXPORTER=none.
Prefix the existing uvicorn command with `opentelemetry-instrument`.
Keep header capture disabled. Review query strings and redact sensitive attributes
at the collector before exporting. Use a local collector for private workloads.

# Upstream unavailable

**Signals:** 502 bad gateway, 503 service unavailable, 504 gateway timeout, connect() failed, connection refused, no live upstreams, nginx upstream

## Check
- `kubectl get endpoints SERVICE`: any ready backends
- Readiness probe and recent deployments

## Fix
- Roll back the last deployment or restore healthy replicas.

# DNS resolution failure

**Signals:** no such host, could not resolve host, temporary failure in name resolution, NXDOMAIN, SERVFAIL, lookup

## Check
- `kubectl exec POD -- nslookup NAME`
- CoreDNS pod health and logs

## Fix
- Correct the service name, or restore the cluster DNS and upstream resolver.

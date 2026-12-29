# Container out of memory

**Signals:** OOMKilled, exit code 137, out of memory, killed process, java heap space, cannot allocate memory

## Check
- `kubectl describe pod POD`: last state and memory limit
- `kubectl top pod POD`: usage against the limit

## Fix
- Raise the limit if usage is legitimate, otherwise find the leak from a heap profile.

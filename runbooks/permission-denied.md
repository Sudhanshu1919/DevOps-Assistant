# Permission denied

**Signals:** permission denied, EACCES, forbidden, cannot list resource, access denied, not authorized, RBAC

## Check
- `kubectl auth can-i VERB RESOURCE --as=IDENTITY`
- File owner and mode, or the IAM policy

## Fix
- Grant the single missing permission. Do not widen to admin.

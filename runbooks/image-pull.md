# Image pull failure

**Signals:** ImagePullBackOff, ErrImagePull, failed to pull image, manifest unknown, pull access denied, registry

## Check
- `kubectl describe pod POD`: exact registry response
- Tag exists and the pull secret is in this namespace

## Fix
- Correct the tag or renew the registry credential.

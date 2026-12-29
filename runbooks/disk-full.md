# Disk full

**Signals:** No space left on device, ENOSPC, disk usage, filesystem full, write failed

## Check
- `df -h` and `df -i`: blocks and inodes
- `du -xsh /var/* | sort -h`: largest directories

## Fix
- Rotate logs, prune unused images, then expand the volume.

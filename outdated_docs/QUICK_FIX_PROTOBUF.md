# Quick Fix for Protobuf Errors

## Current Error
```
TypeError: Couldn't build proto file into descriptor pool: duplicate file name common.proto
```

## Root Cause
The protobuf files haven't been regenerated with the fixed import statements yet. The old generated files still have absolute imports.

## Solution - Run These Commands

### Step 1: Regenerate Protocol Buffers
```bash
cd /home/yosh/gitrepos/OmRAG/shared/schemas
./generate.sh
```

### Step 2: Verify the fixes were applied
```bash
# Check that imports are now relative
grep "from \. import common_pb2" shared/schemas/python/principle_pb2.py
```

Expected output:
```python
from . import common_pb2 as common__pb2
```

### Step 3: Restart the affected services
```bash
cd /home/yosh/gitrepos/OmRAG
docker compose restart semantic-memory-service episodic-memory-service
```

### Step 4: Check the logs
```bash
docker compose logs semantic-memory-service | grep -i "error\|traceback"
```

Should show no import errors!

## Why This Happened

1. The `generate.sh` script was updated to fix imports
2. But the script wasn't run yet to regenerate the `.py` files
3. The old `.py` files still have the broken absolute imports
4. When Python loads `principle_pb2.py`, it tries to `import common_pb2` (absolute)
5. Then it also loads `from . import common_pb2` (relative)
6. This causes the "duplicate file name" error

## The Fix Applied

The updated `generate.sh` (lines 52-61) now automatically converts ALL imports:
- `import common_pb2 as common__pb2` → `from . import common_pb2 as common__pb2`
- `import episode_pb2` → `from . import episode_pb2`

This ensures all protobuf files use **relative imports only**, preventing the duplicate descriptor pool error.

---

## TL;DR - Just Run This:

```bash
cd /home/yosh/gitrepos/OmRAG/shared/schemas && \
./generate.sh && \
cd ../.. && \
docker compose restart semantic-memory-service episodic-memory-service
```

Done! ✅

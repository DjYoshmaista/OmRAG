# Protocol Buffer Import Fix Instructions

## Issues Fixed

### 1. **Python Import Error** - `ModuleNotFoundError: No module named 'common_pb2'`

**Root Cause**: Generated Python protobuf files were using absolute imports (`import common_pb2`) instead of relative imports (`from . import common_pb2`).

**Fix Applied**: Updated `generate.sh` to automatically convert all absolute imports to relative imports for all generated Python files.

### 2. **Go Generation Error** - Missing `go_package` option

**Root Cause**: Proto files didn't specify the `go_package` option, which is required for Go code generation.

**Fix Applied**: Added `option go_package` to all `.proto` files:
- `common.proto` → `github.com/omega-rag/orag/shared/schemas/go/common`
- `principle.proto` → `github.com/omega-rag/orag/shared/schemas/go/principle`
- `memory_operation.proto` → `github.com/omega-rag/orag/shared/schemas/go/memory_operation`
- `plan.proto` → `github.com/omega-rag/orag/shared/schemas/go/plan`
- `execution_result.proto` → `github.com/omega-rag/orag/shared/schemas/go/execution_result`
- `cache_entry.proto` → `github.com/omega-rag/orag/shared/schemas/go/cache_entry`
- `retrieval_request.proto` → `github.com/omega-rag/orag/shared/schemas/go/retrieval_request`
- `episode.proto` → Already had `go_package` set

## How to Regenerate

Run the generation script from the schemas directory:

```bash
cd shared/schemas
./generate.sh
```

This will:
1. Generate Python, Go, C++, and Java bindings
2. Automatically fix all Python imports to use relative imports
3. Create proper `__init__.py` for the Python package

## Verification

After regeneration, verify the fixes:

### 1. Check Python imports
```bash
grep "^from \. import" shared/schemas/python/*_pb2.py
```

Should show lines like:
```python
from . import common_pb2 as common__pb2
```

### 2. Test Python imports
```bash
python3 -c "from shared.schemas.python import principle_pb2; print('✓ Import successful')"
```

### 3. Restart affected services
```bash
docker compose restart semantic-memory-service episodic-memory-service
```

## Files Modified

### Updated Scripts:
- `shared/schemas/generate.sh` - Added comprehensive import fixing for all Python files

### Updated Proto Files (added go_package):
- `shared/schemas/common.proto`
- `shared/schemas/principle.proto`
- `shared/schemas/memory_operation.proto`
- `shared/schemas/plan.proto`
- `shared/schemas/execution_result.proto`
- `shared/schemas/cache_entry.proto`
- `shared/schemas/retrieval_request.proto`

## Next Steps

1. **Regenerate protobuf files**:
   ```bash
   cd shared/schemas
   ./generate.sh
   ```

2. **Verify Python imports are fixed**:
   ```bash
   head -30 shared/schemas/python/principle_pb2.py | grep "import common_pb2"
   ```
   Should show: `from . import common_pb2 as common__pb2`

3. **Restart Docker services**:
   ```bash
   docker compose restart
   ```

4. **Check service logs**:
   ```bash
   docker compose logs semantic-memory-service | grep -i "modulenotfounderror"
   ```
   Should show no errors.

## Status

✅ **generate.sh updated** - Now fixes imports in ALL Python protobuf files
✅ **go_package options added** - All proto files now have proper Go package paths
⏳ **Waiting for regeneration** - Run `./generate.sh` to apply fixes

Once you run `./generate.sh`, the `ModuleNotFoundError: No module named 'common_pb2'` error will be resolved!

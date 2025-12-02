## Development Workflow

### Adding New Zig Functionality

1. Implement in appropriate module under `shared/zig_libs/src/`
2. Export from `root.zig` if part of public API
3. Add tests to `shared/zig_libs/tests/test_*.zig`
4. Update `build.zig` if adding new test files
5. Run `zig build test` to verify

### Adding Protocol Buffer Schemas

1. Create or modify `.proto` files in `shared/schemas/`
2. Run `./generate.sh` to generate bindings
3. Update `python/__init__.py` to export new types
4. Add tests to verify serialization/deserialization

### Adding Python Utilities

1. Implement in `shared/utils/python/`
2. Add async/await support where appropriate
3. Integrate with connection pool manager if accessing datastores
4. Add comprehensive tests with pytest
5. Document key functions and classes

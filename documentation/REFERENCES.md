## Essential Build Commands

### Zig Libraries

Located in `shared/zig_libs/`:

```bash
# Build the Zig libraries
cd shared/zig_libs
zig build

# Run all tests
zig build test

# Run the demo executable
zig build run
```

#### Key Files Reference
## Project Glossary/References
- All files are located using the relative filepath from the root of the project
- All files may be referenced at ANY time by Claude Code or any other developer
- All files should be updated and reviewed before and after development sessions
- If the files' and their contents don't provide sufficient context, they should be updated and the lead developer queried for information to clarify whatever queries the agent or developer has
- Once the lead developer has provided the necessary information, the file should be updated and reviewed again

# Files
---
| File | Description | Status |
|------|-------------|--------|
| `shared/zig_libs/src/root.zig` | Zig library entry point | ✅ Complete |
| `shared/zig_libs/src/math/vector_ops.zig` | Vector operations | ✅ Complete |
| `shared/zig_libs/src/math/distance.zig` | Distance metrics | ✅ Complete |
| `shared/zig_libs/src/math/similarity.zig` | Similarity metrics | ✅ Complete |
| `shared/zig_libs/src/math/matrix_ops.zig` | Matrix operations | ✅ Complete |
| `shared/schemas/episode.proto` | Episode protocol buffer | ✅ Complete |
| `shared/utils/python/connection_pool.py` | Connection pool manager | ✅ Complete |
| `shared/schemas/python/filter_helpers.py` | Filter helper functions | ✅ Complete |
| `documentation/TODO.md` | Comprehensive task list | ✅ Complete/Mutable|
| `documentation/TROUBLESHOOTING.md` | Comprehensive Troubleshooting Guide | Mutable|
| `documentation/DESIGN_RULES.md` | Rules for Design Decisions | In-Progress/Mutable |
| `documentation/LANGUAGE_RULES.md` | Rules for using different programming and scripting languages | In-Progress/Mutable |
| `documentation/ARCHITECTURE.md` | Comprehensive architectural guide for the program and its various modules | In-Progress/Mutable |
| `documentation/ERRORS.md` | Comprehensive list of errors to be fixed | In-Progress/Mutable |
| `documentation/PROJECT_STATE.md` | Comprehensive overview of the current state of the project | In-progress/Mutable |
| `documentation/SERVICES.md` | Comprehensive overview of the list of services | In-Progress/Mutable |
| `documentation/DEVELOPMENT_PROGRESS.md` | Comprehensive overview of the current progress of the project | In-Progress |
| `GEMINI.md` | Documented task and development history for the project | Changing/Mutable |
| `README.md` | Review of the project as a whole | Mutable/Changing |

## References

- **Complete system documentation**: `documentation/COMPREHENSIVE_REFERENCE.md` ⭐ **PRIMARY REFERENCE**
- **Architecture and roadmap**: `documentation/ARCHITECTURE.md`
- **Error tracking and fixes**: `ERRORS_TO_FIX.md` ⭐ **KNOWN ISSUES & FIX PRIORITIES**
- **Comprehensive debugging guide**: `COMPREHENSIVE_DEBUGGING_GUIDE.md` ⭐ **DEBUGGING & FIX PLAN**
  - Complete analysis of all current errors and issues
  - Priority-ordered fix plan with code examples
  - Service log analysis and container health status
  - Test results breakdown (79.8% integration pass rate)
  - Quick reference commands for debugging
  - Success criteria and verification steps
  - **Use this for:** Systematic error resolution, test failure investigation, achieving >98% pass rate
- **Development history**: `GEMINI.md` (tracks session-by-session changes)
- **Service-specific docs**: `services/*/README.md` for individual services
- **Quick reference**: `CLAUDE.md` (this file) for common patterns and commands


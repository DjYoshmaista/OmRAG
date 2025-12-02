## Service Documentation

Each service has its own README with detailed API documentation:

- `services/api_gateway/README.md` - HTTP gateway with routing and rate limiting
- `services/vector_store_service/README.md` - Milvus vector storage API
- `services/embedding_service/README.md` - Text embedding generation API
- `services/auth_service/README.md` - JWT-based authentication and authorization API
- `services/monitoring_aggregator_service/README.md` - Hierarchical monitoring aggregation API

## Documentation System

### Core Documentation Files

The project maintains a comprehensive, layered documentation system:

1. **`documentation/COMPREHENSIVE_REFERENCE.md`** - **PRIMARY REFERENCE**
   - Complete system documentation covering all components
   - Detailed API documentation for all services
   - Function/method/class references with usage examples
   - Architecture diagrams and data flow explanations
   - Code patterns and best practices
   - **Update this file when**:
     - Adding new services or major features
     - Changing APIs or interfaces
     - Adding new Zig libraries or Protocol Buffer schemas
     - Modifying architectural patterns

2. **`documentation/ARCHITECTURE.md`**
   - High-level system architecture
   - 22-phase development roadmap
   - Technology stack decisions
   - Deployment strategies

3. **`services/*/README.md`**
   - Service-specific documentation
   - API endpoint details
   - Configuration options
   - Usage examples and troubleshooting

4. **`GEMINI.md`**
   - Session-by-session development changelog
   - Tracks what was built, when, and why
   - Historical context for decisions

5. **`CLAUDE.md`** (this file)
   - Quick reference for Claude Code sessions
   - Common commands and patterns
   - Project status and priorities

### Documentation Workflow Rules

**IMPORTANT: Follow these rules during all development sessions:**

#### 1. When Adding New Features

After implementing a new feature (service, library, schema, etc.):

1. **Update `COMPREHENSIVE_REFERENCE.md`** with:
   - Component purpose and architecture
   - All public APIs, functions, methods, classes
   - Usage examples with code snippets
   - Configuration options
   - Integration points with other services

2. **Update service README** (`services/*/README.md`) with:
   - Detailed endpoint documentation
   - Request/response examples
   - Configuration environment variables
   - Running instructions

3. **Update `CLAUDE.md`**:
   - Add to "Project Status" section
   - Update "Common Patterns" if introducing new patterns
   - Add to "Service Documentation" references

4. **Update `GEMINI.md`**:
   - Append development session notes
   - Document key decisions and rationale

#### 2. When Modifying Existing Features

When changing APIs, refactoring, or updating implementations:

1. **Update `COMPREHENSIVE_REFERENCE.md`**:
   - Revise affected sections
   - Update code examples if APIs changed
   - Add migration notes if breaking changes

2. **Update service README**:
   - Revise endpoint documentation
   - Update examples
   - Add deprecation notices if needed

3. **Add to `GEMINI.md`**:
   - Document what changed and why
   - Note any breaking changes

#### 3. Documentation Verification

Before completing a development session:

- [ ] All new code has corresponding documentation
- [ ] `COMPREHENSIVE_REFERENCE.md` is updated with new APIs
- [ ] Service READMEs are current
- [ ] Examples in documentation are tested and work
- [ ] `CLAUDE.md` project status reflects current state

#### 4. Documentation Standards

**Code Examples**:
- Must be complete and runnable
- Include imports and initialization
- Show realistic use cases
- Include error handling where relevant

**API Documentation**:
- Document all parameters with types
- Specify return types
- List possible errors/exceptions
- Include usage examples

**Service Documentation**:
- List all endpoints with HTTP methods
- Provide curl examples
- Document all configuration options
- Include troubleshooting section

### Quick Documentation Commands

```bash
# View comprehensive reference
cat documentation/COMPREHENSIVE_REFERENCE.md

# Find specific API documentation
grep -A 20 "class YourClass" documentation/COMPREHENSIVE_REFERENCE.md

# List all service READMEs
find services -name "README.md"

# Check project status
head -50 CLAUDE.md | grep -A 30 "Project Status"
```

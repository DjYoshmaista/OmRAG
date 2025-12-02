# O-RAG Frontend Monorepo

Modern, type-safe React frontend for the Omega-RAG system. Built with Next.js 14, TypeScript, and Turborepo.

## 🏗️ Architecture

This monorepo uses **pnpm workspaces** and **Turborepo** for efficient package management and build orchestration.

```
frontend/
├── apps/
│   └── web/              # Next.js 14 main application
├── packages/
│   ├── types/            # TypeScript types for all 17 backend services
│   ├── api-client/       # HTTP clients for backend communication
│   ├── ui/               # Shared UI components (Radix UI + Tailwind)
│   ├── utils/            # Shared utility functions
│   ├── auth-admin/       # Authentication & admin features
│   ├── planner/          # Task planning interface
│   ├── executor/         # Execution monitoring
│   ├── memory/           # Memory management (episodic, semantic, search)
│   ├── ai-config/        # LLM config, agents, training, knowledge base
│   └── monitoring/       # System health & dashboards
└── [config files]
```

## 🚀 Quick Start

### Prerequisites

- Node.js >= 20.0.0
- pnpm >= 9.0.0

### Installation

```bash
# From the frontend directory
pnpm install
```

### Development

```bash
# Start all apps in dev mode
pnpm dev

# Start specific package
pnpm --filter @omrag/web dev

# Build all packages
pnpm build

# Run tests
pnpm test

# Type checking
pnpm type-check

# Linting
pnpm lint
```

## 📦 Packages

### Core Packages (Week 5)

- **@omrag/types** - TypeScript definitions for all backend services
- **@omrag/api-client** - HTTP clients with error handling and retries
- **@omrag/ui** - Reusable UI components built with Radix UI
- **@omrag/utils** - Shared utility functions

### Feature Packages (Week 6-9)

- **@omrag/auth-admin** - Authentication and admin dashboard
- **@omrag/planner** - Task planning interface
- **@omrag/executor** - Execution monitoring and logs
- **@omrag/memory** - Memory management UI
- **@omrag/ai-config** - LLM configuration and agent management
- **@omrag/monitoring** - System health monitoring

## 🔧 Development Guidelines

### Package Structure

Each package follows a consistent structure:

```
package/
├── src/
│   ├── index.ts          # Main export
│   ├── [feature]/        # Feature directories
│   └── types.ts          # Local types
├── package.json
├── tsconfig.json
└── README.md
```

### Naming Conventions

- **Components**: PascalCase (`UserProfile`, `TaskList`)
- **Hooks**: camelCase with `use` prefix (`useAuth`, `useTask`)
- **Utilities**: camelCase (`formatDate`, `validateEmail`)
- **Types**: PascalCase (`User`, `Task`)

### Backend Integration

All 17 backend services are available:

| Service | Port | Package |
|---------|------|---------|
| Vector Store | 8001 | @omrag/api-client |
| Embedding | 8002 | @omrag/api-client |
| Working Memory | 8003 | @omrag/memory |
| Episodic Memory | 8004 | @omrag/memory |
| Semantic Memory | 8005 | @omrag/memory |
| Caching | 8006 | @omrag/api-client |
| Memory Manager | 8007 | @omrag/memory |
| Consolidation | 8008 | @omrag/memory |
| Distillation | 8009 | @omrag/api-client |
| Meta Planner | 8010 | @omrag/planner |
| Executor | 8011 | @omrag/executor |
| Auth | 8013 | @omrag/auth-admin |
| LLM Config | 8014 | @omrag/ai-config |
| Training | 8015 | @omrag/ai-config |
| Knowledge Base | 8016 | @omrag/ai-config |
| Agent Management | 8017 | @omrag/ai-config |
| Monitoring | 8012 | @omrag/monitoring |

## 🧪 Testing

```bash
# Run all tests
pnpm test

# Run tests for specific package
pnpm --filter @omrag/types test

# Run E2E tests
pnpm --filter @omrag/web test:e2e
```

## 📝 Contributing

1. Create feature branch from `main`
2. Follow naming conventions and structure
3. Add tests for new features
4. Run `pnpm type-check` and `pnpm lint`
5. Submit PR with clear description

## 📚 Documentation

- [Architecture Overview](../documentation/FRONTEND_ARCHITECTURE.md)
- [Integration Guide](../documentation/FRONTEND_INTEGRATION_GUIDE.md)
- [API Documentation](./docs/API.md)

## 🛠️ Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript 5.5+
- **UI Library**: React 18
- **Component Library**: Radix UI
- **Styling**: Tailwind CSS
- **Build Tool**: Turborepo
- **Package Manager**: pnpm
- **Testing**: Vitest + Playwright
- **State Management**: Zustand
- **Data Fetching**: TanStack Query (React Query)

## 📄 License

MIT

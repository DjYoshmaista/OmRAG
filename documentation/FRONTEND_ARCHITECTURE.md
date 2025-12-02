# OmRAG Frontend Architecture - Comprehensive Breakdown

**Version:** 1.0.0
**Last Updated:** November 25, 2025
**Status:** Design Document

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Module Structure](#module-structure)
3. [Phase-by-Phase Breakdown](#phase-by-phase-breakdown)
4. [Component Inventory](#component-inventory)
5. [Integration Points](#integration-points)
6. [Development Roadmap](#development-roadmap)

---

## Architecture Overview

### Design Principles

1. **Modularity**: Each major feature is a standalone module/package
2. **Low Coupling**: Modules communicate through well-defined interfaces
3. **High Cohesion**: Related functionality grouped within modules
4. **Reusability**: Shared components in core UI library
5. **Type Safety**: Full TypeScript coverage
6. **Testability**: Each module independently testable

### Monorepo Structure

We'll use a **pnpm workspace monorepo** with the following structure:

```
frontend/
├── package.json                    # Root package.json with workspace config
├── pnpm-workspace.yaml            # Workspace configuration
├── tsconfig.json                  # Root TypeScript config
├── .eslintrc.js                   # Shared ESLint config
├── .prettierrc                    # Code formatting
│
├── packages/                      # All modules/packages
│   ├── core/                      # Core infrastructure
│   │   ├── api-client/           # @omrag/api-client
│   │   ├── types/                # @omrag/types
│   │   ├── utils/                # @omrag/utils
│   │   └── ui/                   # @omrag/ui
│   │
│   ├── features/                  # Feature modules
│   │   ├── auth/                 # @omrag/auth
│   │   ├── planner/              # @omrag/planner
│   │   ├── executor/             # @omrag/executor
│   │   ├── memory/               # @omrag/memory
│   │   ├── embeddings/           # @omrag/embeddings
│   │   ├── monitoring/           # @omrag/monitoring
│   │   ├── admin/                # @omrag/admin
│   │   ├── llm-config/           # @omrag/llm-config
│   │   ├── training/             # @omrag/training
│   │   ├── knowledge-base/       # @omrag/knowledge-base
│   │   └── agents/               # @omrag/agents
│   │
│   └── apps/                      # Applications
│       ├── web/                  # Main Next.js application
│       └── docs/                 # Documentation site (Docusaurus)
│
├── scripts/                       # Build and dev scripts
│   ├── build-all.sh
│   ├── test-all.sh
│   └── dev.sh
│
└── docker/                        # Frontend Docker configs
    ├── Dockerfile.web
    └── docker-compose.frontend.yml
```

### Technology Stack

**Core Framework:**
- Next.js 14 (App Router)
- React 18
- TypeScript 5+

**State Management:**
- TanStack Query (React Query) - Server state
- Zustand - Client state
- React Context - Cross-cutting concerns

**UI/Styling:**
- Tailwind CSS
- Radix UI primitives
- Framer Motion (animations)
- Recharts (data visualization)

**Build Tools:**
- pnpm workspaces
- Turborepo (monorepo build system)
- ESBuild (bundling)

**Testing:**
- Vitest (unit tests)
- Playwright (E2E tests)
- Testing Library (component tests)

**Code Quality:**
- ESLint
- Prettier
- TypeScript strict mode
- Husky (pre-commit hooks)

---

## Module Structure

### Core Modules

#### 1. `@omrag/types`

**Purpose**: Shared TypeScript types and interfaces

**Contents:**
```typescript
// src/api/
- auth.types.ts         # Auth-related types
- memory.types.ts       # Memory service types
- planner.types.ts      # Planning types
- executor.types.ts     # Execution types
- llm.types.ts          # LLM configuration types
- agent.types.ts        # Agent types
- training.types.ts     # Training types

// src/models/
- user.model.ts         # User data model
- episode.model.ts      # Episode model
- principle.model.ts    # Principle model
- plan.model.ts         # Plan model
- agent.model.ts        # Agent model

// src/common/
- base.types.ts         # Base types (Pagination, ApiResponse, etc.)
- error.types.ts        # Error types
```

**Example:**
```typescript
// src/models/episode.model.ts
export interface Episode {
  episode_id: string;
  problem: Problem;
  plan: Plan;
  trajectory: Trajectory;
  outcome: Outcome;
  quality_score: number;
  timestamp: string;
  metadata: Record<string, string>;
}

export interface Problem {
  text: string;
  domain: string;
  category: string;
  difficulty: number;
}

// ... more interfaces
```

**Dependencies:**
- None (pure types)

**Package.json:**
```json
{
  "name": "@omrag/types",
  "version": "1.0.0",
  "main": "./dist/index.js",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": "./dist/index.js",
    "./auth": "./dist/api/auth.types.js",
    "./memory": "./dist/api/memory.types.js"
  }
}
```

---

#### 2. `@omrag/utils`

**Purpose**: Shared utility functions

**Contents:**
```typescript
// src/formatters/
- date.formatter.ts      # Date formatting utilities
- number.formatter.ts    # Number formatting
- text.formatter.ts      # Text utilities

// src/validators/
- schema.validator.ts    # Zod schemas
- input.validator.ts     # Input validation

// src/helpers/
- storage.helper.ts      # localStorage/sessionStorage wrappers
- url.helper.ts          # URL building
- retry.helper.ts        # Retry logic with backoff
- debounce.helper.ts     # Debounce/throttle
```

**Example:**
```typescript
// src/helpers/retry.helper.ts
export async function retryWithBackoff<T>(
  fn: () => Promise<T>,
  options: RetryOptions = {}
): Promise<T> {
  const {
    maxRetries = 3,
    baseDelay = 1000,
    maxDelay = 10000,
    onRetry
  } = options;

  for (let attempt = 0; attempt < maxRetries; attempt++) {
    try {
      return await fn();
    } catch (error) {
      if (attempt === maxRetries - 1) throw error;

      const delay = Math.min(baseDelay * Math.pow(2, attempt), maxDelay);
      onRetry?.(attempt + 1, delay, error);
      await new Promise(resolve => setTimeout(resolve, delay));
    }
  }
  throw new Error('Unreachable');
}
```

**Dependencies:**
- zod (validation)
- date-fns (date utilities)

---

#### 3. `@omrag/api-client`

**Purpose**: Centralized API communication layer

**Contents:**
```typescript
// src/core/
- base-client.ts         # Base HTTP client with interceptors
- config.ts              # API endpoints configuration

// src/clients/
- auth.client.ts         # Auth service client
- planner.client.ts      # Planner service client
- executor.client.ts     # Executor service client
- memory.client.ts       # Memory services client
- embedding.client.ts    # Embedding service client
- monitoring.client.ts   # Monitoring service client
- training.client.ts     # Training service client (NEW)
- llm.client.ts          # LLM config service client (NEW)
- agent.client.ts        # Agent management client (NEW)
- knowledge.client.ts    # Knowledge base client (NEW)

// src/hooks/
- useAuth.ts             # Auth hooks
- usePlanner.ts          # Planning hooks
- useMemory.ts           # Memory hooks
- useLLM.ts              # LLM config hooks (NEW)
- useAgent.ts            # Agent hooks (NEW)
- useTraining.ts         # Training hooks (NEW)
```

**Example:**
```typescript
// src/core/base-client.ts
import axios, { AxiosInstance, AxiosRequestConfig } from 'axios';

export class BaseApiClient {
  protected client: AxiosInstance;

  constructor(baseURL: string, config?: AxiosRequestConfig) {
    this.client = axios.create({
      baseURL,
      timeout: 30000,
      ...config
    });

    this.setupInterceptors();
  }

  private setupInterceptors() {
    // Request interceptor: Add auth token
    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('access_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    // Response interceptor: Handle token refresh
    this.client.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config;

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const newToken = await this.refreshToken();
            originalRequest.headers.Authorization = `Bearer ${newToken}`;
            return this.client(originalRequest);
          } catch (refreshError) {
            // Redirect to login
            window.location.href = '/login';
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );
  }

  private async refreshToken(): Promise<string> {
    const refreshToken = localStorage.getItem('refresh_token');
    const response = await axios.post(
      `${this.client.defaults.baseURL}/api/v1/auth/refresh`,
      { refresh_token: refreshToken }
    );

    localStorage.setItem('access_token', response.data.access_token);
    return response.data.access_token;
  }

  protected async get<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.get<T>(url, config);
    return response.data;
  }

  protected async post<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.post<T>(url, data, config);
    return response.data;
  }

  // ... put, delete, patch methods
}
```

```typescript
// src/clients/llm.client.ts (NEW)
import { BaseApiClient } from '../core/base-client';
import type { LLMConfig, LLMModel, ModelDeployment } from '@omrag/types/llm';

export class LLMClient extends BaseApiClient {
  constructor() {
    super(process.env.NEXT_PUBLIC_LLM_CONFIG_URL || 'http://localhost:8014');
  }

  // List available LLM providers
  async listProviders() {
    return this.get<{ providers: string[] }>('/api/v1/llm/providers');
  }

  // List available models for a provider
  async listModels(provider: string) {
    return this.get<{ models: LLMModel[] }>(`/api/v1/llm/providers/${provider}/models`);
  }

  // Get user's LLM configuration
  async getConfig() {
    return this.get<LLMConfig>('/api/v1/llm/config');
  }

  // Update LLM configuration
  async updateConfig(config: Partial<LLMConfig>) {
    return this.post<LLMConfig>('/api/v1/llm/config', config);
  }

  // Deploy a model configuration
  async deployModel(deployment: ModelDeployment) {
    return this.post<{ deployment_id: string }>('/api/v1/llm/deploy', deployment);
  }

  // Test LLM configuration with a sample prompt
  async testConfig(configId: string, prompt: string) {
    return this.post<{ response: string; latency: number }>('/api/v1/llm/test', {
      config_id: configId,
      prompt
    });
  }
}

export const llmClient = new LLMClient();
```

**Dependencies:**
- axios
- @omrag/types
- @omrag/utils

---

#### 4. `@omrag/ui`

**Purpose**: Shared UI component library

**Contents:**
```typescript
// src/components/
- Button/
  - Button.tsx
  - Button.test.tsx
  - Button.stories.tsx
  - index.ts
- Input/
- Card/
- Modal/
- Dropdown/
- Table/
- Tabs/
- Badge/
- Alert/
- Spinner/
- Progress/
- Toast/
- Avatar/
- Tooltip/

// src/layouts/
- DashboardLayout/
- AuthLayout/
- EmptyLayout/

// src/hooks/
- useTheme.ts
- useToast.ts
- useModal.ts
- useMediaQuery.ts

// src/providers/
- ThemeProvider.tsx
- ToastProvider.tsx

// src/styles/
- globals.css
- tailwind.config.js
```

**Example:**
```typescript
// src/components/Button/Button.tsx
import React from 'react';
import { cva, type VariantProps } from 'class-variance-authority';

const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-md font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 disabled:pointer-events-none disabled:opacity-50',
  {
    variants: {
      variant: {
        primary: 'bg-blue-600 text-white hover:bg-blue-700',
        secondary: 'bg-gray-200 text-gray-900 hover:bg-gray-300',
        outline: 'border border-gray-300 hover:bg-gray-100',
        ghost: 'hover:bg-gray-100',
        danger: 'bg-red-600 text-white hover:bg-red-700'
      },
      size: {
        sm: 'h-8 px-3 text-sm',
        md: 'h-10 px-4',
        lg: 'h-12 px-6 text-lg'
      }
    },
    defaultVariants: {
      variant: 'primary',
      size: 'md'
    }
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  isLoading?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, isLoading, children, ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={buttonVariants({ variant, size, className })}
        disabled={isLoading || props.disabled}
        {...props}
      >
        {isLoading && <Spinner className="mr-2 h-4 w-4" />}
        {children}
      </button>
    );
  }
);

Button.displayName = 'Button';
```

**Dependencies:**
- react
- tailwindcss
- class-variance-authority
- @radix-ui/react-* (primitives)
- framer-motion

---

### Feature Modules

#### 5. `@omrag/auth`

**Purpose**: Authentication and user management

**Contents:**
```typescript
// src/components/
- LoginForm/
- RegisterForm/
- PasswordChangeForm/
- UserProfile/
- ProtectedRoute/

// src/hooks/
- useAuth.ts
- useUser.ts

// src/contexts/
- AuthContext.tsx

// src/api/
- auth.api.ts

// src/utils/
- token.utils.ts
- validation.ts
```

**Key Components:**

1. **LoginForm.tsx**
```typescript
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Button, Input } from '@omrag/ui';
import { useAuth } from '../hooks/useAuth';

const loginSchema = z.object({
  username: z.string().min(1, 'Username required'),
  password: z.string().min(1, 'Password required')
});

type LoginFormData = z.infer<typeof loginSchema>;

export function LoginForm() {
  const { login, isLoading } = useAuth();
  const { register, handleSubmit, formState: { errors } } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema)
  });

  const onSubmit = async (data: LoginFormData) => {
    await login(data.username, data.password);
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <Input
        {...register('username')}
        label="Username"
        error={errors.username?.message}
      />
      <Input
        {...register('password')}
        type="password"
        label="Password"
        error={errors.password?.message}
      />
      <Button type="submit" isLoading={isLoading} className="w-full">
        Login
      </Button>
    </form>
  );
}
```

2. **useAuth.ts**
```typescript
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { authClient } from '@omrag/api-client';
import { useRouter } from 'next/navigation';

export function useAuth() {
  const router = useRouter();
  const queryClient = useQueryClient();

  const { data: user, isLoading: isLoadingUser } = useQuery({
    queryKey: ['auth', 'user'],
    queryFn: () => authClient.getCurrentUser(),
    retry: false,
    enabled: !!localStorage.getItem('access_token')
  });

  const loginMutation = useMutation({
    mutationFn: ({ username, password }: { username: string; password: string }) =>
      authClient.login(username, password),
    onSuccess: (data) => {
      queryClient.setQueryData(['auth', 'user'], data.user);
      router.push('/dashboard');
    }
  });

  const logoutMutation = useMutation({
    mutationFn: () => authClient.logout(),
    onSuccess: () => {
      queryClient.clear();
      localStorage.clear();
      router.push('/login');
    }
  });

  return {
    user,
    isAuthenticated: !!user,
    isLoading: isLoadingUser,
    login: loginMutation.mutateAsync,
    logout: logoutMutation.mutateAsync,
    isLoggingIn: loginMutation.isPending
  };
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- react-hook-form
- zod
- @tanstack/react-query

---

#### 6. `@omrag/planner`

**Purpose**: Task planning interface

**Contents:**
```typescript
// src/components/
- ProblemInput/
- PlanViewer/
- SubtaskList/
- PlanConfidenceMeter/
- StrategyDisplay/

// src/hooks/
- usePlanner.ts
- usePlanValidation.ts

// src/utils/
- plan.formatter.ts
```

**Key Components:**

1. **ProblemInput.tsx**
```typescript
import { useState } from 'react';
import { Button, Textarea, Select, Input } from '@omrag/ui';
import { usePlanner } from '../hooks/usePlanner';

export function ProblemInput() {
  const [problem, setProblem] = useState('');
  const [domain, setDomain] = useState('');
  const [category, setCategory] = useState('');
  const { createPlan, isCreating, plan } = usePlanner();

  const handleSubmit = async () => {
    await createPlan({ problem, domain, category });
  };

  return (
    <div className="space-y-4">
      <Textarea
        value={problem}
        onChange={(e) => setProblem(e.target.value)}
        placeholder="Describe your task or problem..."
        rows={6}
        label="Problem Description"
      />

      <div className="grid grid-cols-2 gap-4">
        <Input
          value={domain}
          onChange={(e) => setDomain(e.target.value)}
          placeholder="e.g., data_analysis"
          label="Domain (optional)"
        />
        <Input
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          placeholder="e.g., research"
          label="Category (optional)"
        />
      </div>

      <Button
        onClick={handleSubmit}
        isLoading={isCreating}
        disabled={!problem.trim()}
        className="w-full"
      >
        Generate Plan
      </Button>

      {plan && <PlanViewer plan={plan} />}
    </div>
  );
}
```

2. **usePlanner.ts**
```typescript
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { plannerClient } from '@omrag/api-client';
import type { Plan } from '@omrag/types';

export function usePlanner() {
  const queryClient = useQueryClient();

  const createPlanMutation = useMutation({
    mutationFn: (input: { problem: string; domain?: string; category?: string }) =>
      plannerClient.createPlan(input),
    onSuccess: (plan) => {
      queryClient.setQueryData(['plan', 'latest'], plan);
    }
  });

  const validatePlanMutation = useMutation({
    mutationFn: ({ plan, problem }: { plan: Plan; problem: string }) =>
      plannerClient.validatePlan(plan, problem)
  });

  const refinePlanMutation = useMutation({
    mutationFn: ({ plan, feedback, problem }: { plan: Plan; feedback: string; problem: string }) =>
      plannerClient.refinePlan(plan, feedback, problem)
  });

  return {
    createPlan: createPlanMutation.mutateAsync,
    validatePlan: validatePlanMutation.mutateAsync,
    refinePlan: refinePlanMutation.mutateAsync,
    isCreating: createPlanMutation.isPending,
    isValidating: validatePlanMutation.isPending,
    isRefining: refinePlanMutation.isPending,
    plan: createPlanMutation.data,
    validationResult: validatePlanMutation.data
  };
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- @tanstack/react-query

---

#### 7. `@omrag/executor`

**Purpose**: Plan execution and tracking

**Contents:**
```typescript
// src/components/
- ExecutionTracker/
- StepProgress/
- ExecutionResults/
- ErrorDisplay/
- TrajectoryViewer/

// src/hooks/
- useExecutor.ts
- useExecutionStatus.ts

// src/utils/
- execution.formatter.ts
```

**Key Components:**

1. **ExecutionTracker.tsx**
```typescript
import { useEffect } from 'react';
import { Progress, Card, Badge } from '@omrag/ui';
import { useExecutor } from '../hooks/useExecutor';
import type { Plan } from '@omrag/types';

interface ExecutionTrackerProps {
  plan: Plan;
  onComplete?: (result: any) => void;
}

export function ExecutionTracker({ plan, onComplete }: ExecutionTrackerProps) {
  const { execute, execution, isExecuting } = useExecutor();

  useEffect(() => {
    execute(plan);
  }, [plan]);

  useEffect(() => {
    if (execution && !isExecuting) {
      onComplete?.(execution);
    }
  }, [execution, isExecuting]);

  if (!execution) {
    return <div>Initializing execution...</div>;
  }

  const completedSteps = execution.steps.filter(s => s.success).length;
  const totalSteps = execution.steps.length;
  const progress = (completedSteps / totalSteps) * 100;

  return (
    <Card className="p-6">
      <h3 className="text-lg font-semibold mb-4">Execution Progress</h3>

      <Progress value={progress} className="mb-6" />

      <div className="space-y-3">
        {execution.steps.map((step, idx) => (
          <div key={idx} className="flex items-center gap-3 p-3 border rounded">
            <Badge variant={step.success ? 'success' : 'default'}>
              Step {step.step_number + 1}
            </Badge>
            <div className="flex-1">
              <p className="font-medium">{step.description}</p>
              <p className="text-sm text-gray-600">{step.output}</p>
            </div>
            <span className="text-sm text-gray-500">{step.duration.toFixed(2)}s</span>
          </div>
        ))}
      </div>

      {execution.success && (
        <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded">
          <p className="text-green-800 font-medium">✓ Execution completed successfully</p>
          <p className="text-sm text-green-700">Total duration: {execution.total_duration.toFixed(2)}s</p>
        </div>
      )}

      {execution.error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded">
          <p className="text-red-800 font-medium">✗ Execution failed</p>
          <p className="text-sm text-red-700">{execution.error}</p>
        </div>
      )}
    </Card>
  );
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types

---

#### 8. `@omrag/memory`

**Purpose**: Memory exploration and search

**Contents:**
```typescript
// src/components/
- EpisodeSearch/
- EpisodeCard/
- EpisodeDetail/
- PrincipleSearch/
- PrincipleCard/
- PrincipleDetail/
- MemoryTimeline/
- MemoryFilters/

// src/hooks/
- useEpisodes.ts
- usePrinciples.ts
- useMemorySearch.ts

// src/utils/
- memory.formatter.ts
- similarity.utils.ts
```

**Key Components:**

1. **EpisodeSearch.tsx**
```typescript
import { useState } from 'react';
import { Input, Button, Card } from '@omrag/ui';
import { useEpisodes } from '../hooks/useEpisodes';
import { EpisodeCard } from './EpisodeCard';

export function EpisodeSearch() {
  const [query, setQuery] = useState('');
  const { search, episodes, isSearching } = useEpisodes();

  const handleSearch = () => {
    search(query, { limit: 20 });
  };

  return (
    <div className="space-y-6">
      <div className="flex gap-4">
        <Input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search past tasks..."
          className="flex-1"
          onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
        />
        <Button onClick={handleSearch} isLoading={isSearching}>
          Search
        </Button>
      </div>

      {episodes && episodes.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {episodes.map((episode) => (
            <EpisodeCard key={episode.episode_id} episode={episode} />
          ))}
        </div>
      )}

      {episodes && episodes.length === 0 && (
        <Card className="p-8 text-center text-gray-500">
          No episodes found matching your query
        </Card>
      )}
    </div>
  );
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types

---

#### 9. `@omrag/embeddings`

**Purpose**: Document embedding and similarity search

**Contents:**
```typescript
// src/components/
- DocumentUploader/
- EmbeddingViewer/
- SimilaritySearch/
- CollectionManager/
- VectorVisualizer/

// src/hooks/
- useEmbeddings.ts
- useVectorStore.ts

// src/utils/
- embedding.utils.ts
- file.utils.ts
```

**Key Components:**

1. **DocumentUploader.tsx**
```typescript
import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Button, Progress, Card } from '@omrag/ui';
import { useEmbeddings } from '../hooks/useEmbeddings';

export function DocumentUploader() {
  const { uploadDocuments, isUploading, progress } = useEmbeddings();

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    await uploadDocuments(acceptedFiles);
  }, [uploadDocuments]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/plain': ['.txt'],
      'application/pdf': ['.pdf'],
      'application/json': ['.json']
    }
  });

  return (
    <Card className="p-6">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
          isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'
        }`}
      >
        <input {...getInputProps()} />
        {isDragActive ? (
          <p className="text-blue-600">Drop files here...</p>
        ) : (
          <div>
            <p className="text-gray-600">Drag & drop files here, or click to select</p>
            <p className="text-sm text-gray-500 mt-2">Supported: PDF, TXT, JSON</p>
          </div>
        )}
      </div>

      {isUploading && (
        <div className="mt-4">
          <Progress value={progress} />
          <p className="text-sm text-gray-600 mt-2">Uploading and generating embeddings...</p>
        </div>
      )}
    </Card>
  );
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- react-dropzone

---

#### 10. `@omrag/llm-config` (NEW)

**Purpose**: LLM configuration and model management

**Contents:**
```typescript
// src/components/
- LLMProviderSelector/
- ModelSelector/
- ModelParametersForm/
- PromptTemplateEditor/
- ModelTester/
- DeploymentManager/

// src/hooks/
- useLLMConfig.ts
- useModels.ts
- useDeployment.ts

// src/utils/
- llm.validator.ts
- prompt.formatter.ts
```

**Key Components:**

1. **ModelSelector.tsx**
```typescript
import { useState, useEffect } from 'react';
import { Select, Card, Badge } from '@omrag/ui';
import { useLLMConfig } from '../hooks/useLLMConfig';
import { ModelParametersForm } from './ModelParametersForm';

export function ModelSelector() {
  const [selectedProvider, setSelectedProvider] = useState('openai');
  const [selectedModel, setSelectedModel] = useState('');
  const { providers, models, getModels, updateConfig } = useLLMConfig();

  useEffect(() => {
    if (selectedProvider) {
      getModels(selectedProvider);
    }
  }, [selectedProvider]);

  return (
    <Card className="p-6">
      <h3 className="text-lg font-semibold mb-4">LLM Configuration</h3>

      <div className="space-y-4">
        <Select
          label="Provider"
          value={selectedProvider}
          onChange={(e) => setSelectedProvider(e.target.value)}
          options={providers?.map(p => ({ value: p, label: p })) || []}
        />

        {models && models.length > 0 && (
          <Select
            label="Model"
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            options={models.map(m => ({
              value: m.id,
              label: `${m.name} - ${m.context_window} tokens`
            }))}
          />
        )}

        {selectedModel && (
          <ModelParametersForm
            modelId={selectedModel}
            onSave={(params) => updateConfig({ model: selectedModel, ...params })}
          />
        )}
      </div>
    </Card>
  );
}
```

2. **ModelParametersForm.tsx**
```typescript
import { useForm } from 'react-hook-form';
import { Input, Button, Slider } from '@omrag/ui';

interface ModelParameters {
  temperature: number;
  top_p: number;
  max_tokens: number;
  frequency_penalty: number;
  presence_penalty: number;
}

interface ModelParametersFormProps {
  modelId: string;
  onSave: (params: ModelParameters) => void;
}

export function ModelParametersForm({ modelId, onSave }: ModelParametersFormProps) {
  const { register, handleSubmit, watch, setValue } = useForm<ModelParameters>({
    defaultValues: {
      temperature: 0.7,
      top_p: 1.0,
      max_tokens: 2048,
      frequency_penalty: 0,
      presence_penalty: 0
    }
  });

  const temperature = watch('temperature');
  const top_p = watch('top_p');

  return (
    <form onSubmit={handleSubmit(onSave)} className="space-y-4">
      <div>
        <label className="block text-sm font-medium mb-2">
          Temperature: {temperature.toFixed(2)}
        </label>
        <Slider
          min={0}
          max={2}
          step={0.1}
          value={temperature}
          onChange={(value) => setValue('temperature', value)}
        />
        <p className="text-xs text-gray-500 mt-1">
          Lower = more focused, Higher = more creative
        </p>
      </div>

      <div>
        <label className="block text-sm font-medium mb-2">
          Top P: {top_p.toFixed(2)}
        </label>
        <Slider
          min={0}
          max={1}
          step={0.05}
          value={top_p}
          onChange={(value) => setValue('top_p', value)}
        />
      </div>

      <Input
        {...register('max_tokens', { valueAsNumber: true })}
        type="number"
        label="Max Tokens"
        min={1}
        max={128000}
      />

      <Button type="submit" className="w-full">
        Save Configuration
      </Button>
    </form>
  );
}
```

3. **useLLMConfig.ts**
```typescript
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { llmClient } from '@omrag/api-client';

export function useLLMConfig() {
  const queryClient = useQueryClient();

  const { data: providers } = useQuery({
    queryKey: ['llm', 'providers'],
    queryFn: () => llmClient.listProviders()
  });

  const { data: config } = useQuery({
    queryKey: ['llm', 'config'],
    queryFn: () => llmClient.getConfig()
  });

  const getModelsMutation = useMutation({
    mutationFn: (provider: string) => llmClient.listModels(provider),
    onSuccess: (data, provider) => {
      queryClient.setQueryData(['llm', 'models', provider], data);
    }
  });

  const updateConfigMutation = useMutation({
    mutationFn: (config: any) => llmClient.updateConfig(config),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['llm', 'config'] });
    }
  });

  const testConfigMutation = useMutation({
    mutationFn: ({ configId, prompt }: { configId: string; prompt: string }) =>
      llmClient.testConfig(configId, prompt)
  });

  return {
    providers: providers?.providers || [],
    config,
    models: getModelsMutation.data?.models || [],
    getModels: getModelsMutation.mutateAsync,
    updateConfig: updateConfigMutation.mutateAsync,
    testConfig: testConfigMutation.mutateAsync,
    isUpdating: updateConfigMutation.isPending,
    testResult: testConfigMutation.data
  };
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- @tanstack/react-query

---

#### 11. `@omrag/training` (NEW)

**Purpose**: Model training and fine-tuning interface

**Contents:**
```typescript
// src/components/
- DatasetUploader/
- TrainingConfigForm/
- TrainingMonitor/
- ModelVersioning/
- EvaluationMetrics/
- HyperparameterTuner/

// src/hooks/
- useTraining.ts
- useDatasets.ts
- useEvaluation.ts

// src/utils/
- dataset.validator.ts
- metrics.formatter.ts
```

**Key Components:**

1. **DatasetUploader.tsx**
```typescript
import { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Button, Card, Progress, Table } from '@omrag/ui';
import { useDatasets } from '../hooks/useDatasets';

export function DatasetUploader() {
  const { uploadDataset, isUploading, datasets } = useDatasets();
  const [uploadProgress, setUploadProgress] = useState(0);

  const onDrop = async (files: File[]) => {
    const file = files[0];
    if (file) {
      await uploadDataset(file, {
        onProgress: (progress) => setUploadProgress(progress)
      });
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/json': ['.json'],
      'application/jsonl': ['.jsonl'],
      'text/csv': ['.csv']
    },
    maxFiles: 1
  });

  return (
    <div className="space-y-6">
      <Card className="p-6">
        <h3 className="text-lg font-semibold mb-4">Upload Training Dataset</h3>

        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer ${
            isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'
          }`}
        >
          <input {...getInputProps()} />
          <p className="text-gray-600">
            {isDragActive ? 'Drop dataset here...' : 'Drag & drop dataset or click to select'}
          </p>
          <p className="text-sm text-gray-500 mt-2">
            Supported formats: JSON, JSONL, CSV
          </p>
        </div>

        {isUploading && (
          <div className="mt-4">
            <Progress value={uploadProgress} />
            <p className="text-sm text-gray-600 mt-2">
              Uploading and validating dataset...
            </p>
          </div>
        )}
      </Card>

      {datasets && datasets.length > 0 && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold mb-4">Your Datasets</h3>
          <Table
            columns={[
              { key: 'name', header: 'Name' },
              { key: 'size', header: 'Size' },
              { key: 'created_at', header: 'Created' },
              { key: 'actions', header: 'Actions' }
            ]}
            data={datasets.map(d => ({
              name: d.name,
              size: `${d.row_count} rows`,
              created_at: new Date(d.created_at).toLocaleDateString(),
              actions: (
                <Button size="sm" variant="outline">
                  Use for Training
                </Button>
              )
            }))}
          />
        </Card>
      )}
    </div>
  );
}
```

2. **TrainingMonitor.tsx**
```typescript
import { useEffect } from 'react';
import { Card, Progress, Badge } from '@omrag/ui';
import { Line } from 'react-chartjs-2';
import { useTraining } from '../hooks/useTraining';

interface TrainingMonitorProps {
  trainingJobId: string;
}

export function TrainingMonitor({ trainingJobId }: TrainingMonitorProps) {
  const { getTrainingStatus, status, metrics } = useTraining();

  useEffect(() => {
    const interval = setInterval(() => {
      getTrainingStatus(trainingJobId);
    }, 5000); // Poll every 5 seconds

    return () => clearInterval(interval);
  }, [trainingJobId]);

  if (!status) return <div>Loading...</div>;

  const chartData = {
    labels: metrics?.epochs || [],
    datasets: [
      {
        label: 'Training Loss',
        data: metrics?.train_loss || [],
        borderColor: 'rgb(59, 130, 246)',
        tension: 0.1
      },
      {
        label: 'Validation Loss',
        data: metrics?.val_loss || [],
        borderColor: 'rgb(239, 68, 68)',
        tension: 0.1
      }
    ]
  };

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold">Training Progress</h3>
        <Badge variant={status.state === 'running' ? 'primary' : 'success'}>
          {status.state.toUpperCase()}
        </Badge>
      </div>

      <div className="space-y-6">
        <div>
          <div className="flex justify-between text-sm mb-2">
            <span>Epoch {status.current_epoch} / {status.total_epochs}</span>
            <span>{status.progress.toFixed(1)}%</span>
          </div>
          <Progress value={status.progress} />
        </div>

        {metrics && (
          <div className="h-64">
            <Line data={chartData} options={{ responsive: true, maintainAspectRatio: false }} />
          </div>
        )}

        <div className="grid grid-cols-3 gap-4">
          <div className="p-4 bg-gray-50 rounded">
            <p className="text-sm text-gray-600">Current Loss</p>
            <p className="text-2xl font-semibold">{status.current_loss?.toFixed(4)}</p>
          </div>
          <div className="p-4 bg-gray-50 rounded">
            <p className="text-sm text-gray-600">Learning Rate</p>
            <p className="text-2xl font-semibold">{status.learning_rate?.toExponential(2)}</p>
          </div>
          <div className="p-4 bg-gray-50 rounded">
            <p className="text-sm text-gray-600">Time Remaining</p>
            <p className="text-2xl font-semibold">{status.eta || 'Calculating...'}</p>
          </div>
        </div>
      </div>
    </Card>
  );
}
```

3. **useTraining.ts**
```typescript
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { trainingClient } from '@omrag/api-client';

export function useTraining() {
  const queryClient = useQueryClient();

  const startTrainingMutation = useMutation({
    mutationFn: (config: TrainingConfig) => trainingClient.startTraining(config),
    onSuccess: (data) => {
      queryClient.setQueryData(['training', 'job', data.job_id], data);
    }
  });

  const getStatusMutation = useMutation({
    mutationFn: (jobId: string) => trainingClient.getStatus(jobId),
    onSuccess: (data, jobId) => {
      queryClient.setQueryData(['training', 'status', jobId], data);
    }
  });

  return {
    startTraining: startTrainingMutation.mutateAsync,
    getTrainingStatus: getStatusMutation.mutateAsync,
    status: getStatusMutation.data,
    metrics: getStatusMutation.data?.metrics,
    isStarting: startTrainingMutation.isPending
  };
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- react-chartjs-2
- chart.js
- react-dropzone

---

#### 12. `@omrag/knowledge-base` (NEW)

**Purpose**: Knowledge base management and syncing

**Contents:**
```typescript
// src/components/
- KnowledgeBaseManager/
- DocumentBrowser/
- BulkUploader/
- SyncStatus/
- MetadataEditor/
- CategoryManager/

// src/hooks/
- useKnowledgeBase.ts
- useDocuments.ts
- useSync.ts

// src/utils/
- metadata.utils.ts
- sync.utils.ts
```

**Key Components:**

1. **KnowledgeBaseManager.tsx**
```typescript
import { useState } from 'react';
import { Tabs, Card, Button } from '@omrag/ui';
import { DocumentBrowser } from './DocumentBrowser';
import { BulkUploader } from './BulkUploader';
import { SyncStatus } from './SyncStatus';
import { useKnowledgeBase } from '../hooks/useKnowledgeBase';

export function KnowledgeBaseManager() {
  const [activeTab, setActiveTab] = useState('browse');
  const { stats, sync, isSyncing } = useKnowledgeBase();

  return (
    <div className="space-y-6">
      <Card className="p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold">Knowledge Base</h2>
          <Button onClick={() => sync()} isLoading={isSyncing}>
            Sync Now
          </Button>
        </div>

        {stats && (
          <div className="grid grid-cols-4 gap-4 mb-6">
            <div className="p-4 bg-blue-50 rounded">
              <p className="text-sm text-blue-600">Total Documents</p>
              <p className="text-3xl font-semibold">{stats.total_documents}</p>
            </div>
            <div className="p-4 bg-green-50 rounded">
              <p className="text-sm text-green-600">Total Embeddings</p>
              <p className="text-3xl font-semibold">{stats.total_embeddings}</p>
            </div>
            <div className="p-4 bg-purple-50 rounded">
              <p className="text-sm text-purple-600">Categories</p>
              <p className="text-3xl font-semibold">{stats.categories}</p>
            </div>
            <div className="p-4 bg-orange-50 rounded">
              <p className="text-sm text-orange-600">Last Sync</p>
              <p className="text-sm font-semibold">{stats.last_sync}</p>
            </div>
          </div>
        )}

        <Tabs
          value={activeTab}
          onValueChange={setActiveTab}
          tabs={[
            { value: 'browse', label: 'Browse Documents' },
            { value: 'upload', label: 'Bulk Upload' },
            { value: 'sync', label: 'Sync Status' }
          ]}
        />
      </Card>

      <div>
        {activeTab === 'browse' && <DocumentBrowser />}
        {activeTab === 'upload' && <BulkUploader />}
        {activeTab === 'sync' && <SyncStatus />}
      </div>
    </div>
  );
}
```

2. **BulkUploader.tsx**
```typescript
import { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Card, Button, Progress, Table, Badge } from '@omrag/ui';
import { useDocuments } from '../hooks/useDocuments';

interface UploadFile {
  file: File;
  status: 'pending' | 'uploading' | 'success' | 'error';
  progress: number;
  error?: string;
}

export function BulkUploader() {
  const [files, setFiles] = useState<UploadFile[]>([]);
  const { bulkUpload } = useDocuments();

  const onDrop = (acceptedFiles: File[]) => {
    const newFiles = acceptedFiles.map(file => ({
      file,
      status: 'pending' as const,
      progress: 0
    }));
    setFiles(prev => [...prev, ...newFiles]);
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/markdown': ['.md']
    }
  });

  const handleUpload = async () => {
    await bulkUpload(files.map(f => f.file), {
      onProgress: (index, progress) => {
        setFiles(prev => prev.map((f, i) =>
          i === index ? { ...f, progress, status: 'uploading' as const } : f
        ));
      },
      onSuccess: (index) => {
        setFiles(prev => prev.map((f, i) =>
          i === index ? { ...f, status: 'success' as const, progress: 100 } : f
        ));
      },
      onError: (index, error) => {
        setFiles(prev => prev.map((f, i) =>
          i === index ? { ...f, status: 'error' as const, error: error.message } : f
        ));
      }
    });
  };

  return (
    <Card className="p-6">
      <h3 className="text-lg font-semibold mb-4">Bulk Document Upload</h3>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer mb-6 ${
          isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'
        }`}
      >
        <input {...getInputProps()} />
        <p className="text-gray-600">
          {isDragActive ? 'Drop files here...' : 'Drag & drop documents or click to select'}
        </p>
        <p className="text-sm text-gray-500 mt-2">
          Supported: PDF, TXT, DOC, DOCX, MD
        </p>
      </div>

      {files.length > 0 && (
        <>
          <div className="mb-4">
            <Button onClick={handleUpload} className="w-full">
              Upload {files.length} Document{files.length > 1 ? 's' : ''}
            </Button>
          </div>

          <Table
            columns={[
              { key: 'name', header: 'File Name' },
              { key: 'size', header: 'Size' },
              { key: 'progress', header: 'Progress' },
              { key: 'status', header: 'Status' }
            ]}
            data={files.map((f, idx) => ({
              name: f.file.name,
              size: `${(f.file.size / 1024).toFixed(2)} KB`,
              progress: (
                <Progress value={f.progress} className="w-32" />
              ),
              status: (
                <Badge variant={
                  f.status === 'success' ? 'success' :
                  f.status === 'error' ? 'danger' :
                  f.status === 'uploading' ? 'primary' : 'default'
                }>
                  {f.status}
                </Badge>
              )
            }))}
          />
        </>
      )}
    </Card>
  );
}
```

3. **useKnowledgeBase.ts**
```typescript
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { knowledgeBaseClient } from '@omrag/api-client';

export function useKnowledgeBase() {
  const queryClient = useQueryClient();

  const { data: stats } = useQuery({
    queryKey: ['knowledge-base', 'stats'],
    queryFn: () => knowledgeBaseClient.getStats()
  });

  const syncMutation = useMutation({
    mutationFn: () => knowledgeBaseClient.sync(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['knowledge-base'] });
    }
  });

  return {
    stats,
    sync: syncMutation.mutateAsync,
    isSyncing: syncMutation.isPending
  };
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- react-dropzone

---

#### 13. `@omrag/agents` (NEW)

**Purpose**: Agent definition and management

**Contents:**
```typescript
// src/components/
- AgentBuilder/
- AgentList/
- AgentCard/
- ToolSelector/
- AgentPerformance/
- AgentDeployment/

// src/hooks/
- useAgents.ts
- useTools.ts
- useAgentMetrics.ts

// src/utils/
- agent.validator.ts
- tool.utils.ts
```

**Key Components:**

1. **AgentBuilder.tsx**
```typescript
import { useState } from 'react';
import { Input, Button, Card, Select } from '@omrag/ui';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { ToolSelector } from './ToolSelector';
import { useAgents } from '../hooks/useAgents';

const agentSchema = z.object({
  name: z.string().min(1, 'Name required'),
  description: z.string().min(1, 'Description required'),
  llm_config: z.string(),
  tools: z.array(z.string()).min(1, 'At least one tool required'),
  system_prompt: z.string().optional(),
  max_iterations: z.number().min(1).max(100)
});

type AgentFormData = z.infer<typeof agentSchema>;

export function AgentBuilder() {
  const { createAgent, isCreating } = useAgents();
  const [selectedTools, setSelectedTools] = useState<string[]>([]);

  const { register, handleSubmit, formState: { errors } } = useForm<AgentFormData>({
    resolver: zodResolver(agentSchema),
    defaultValues: {
      max_iterations: 10
    }
  });

  const onSubmit = async (data: AgentFormData) => {
    await createAgent({ ...data, tools: selectedTools });
  };

  return (
    <Card className="p-6">
      <h2 className="text-2xl font-bold mb-6">Create New Agent</h2>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <Input
          {...register('name')}
          label="Agent Name"
          placeholder="My Custom Agent"
          error={errors.name?.message}
        />

        <Input
          {...register('description')}
          label="Description"
          placeholder="Describe what this agent does..."
          error={errors.description?.message}
        />

        <Select
          {...register('llm_config')}
          label="LLM Configuration"
          options={[
            { value: 'gpt4', label: 'GPT-4' },
            { value: 'claude', label: 'Claude 3 Opus' },
            { value: 'custom', label: 'Custom Configuration' }
          ]}
        />

        <div>
          <label className="block text-sm font-medium mb-2">Tools</label>
          <ToolSelector
            selectedTools={selectedTools}
            onSelectionChange={setSelectedTools}
          />
          {errors.tools && (
            <p className="text-sm text-red-600 mt-1">{errors.tools.message}</p>
          )}
        </div>

        <Input
          {...register('system_prompt')}
          as="textarea"
          rows={4}
          label="System Prompt (Optional)"
          placeholder="You are a helpful assistant that..."
        />

        <Input
          {...register('max_iterations', { valueAsNumber: true })}
          type="number"
          label="Max Iterations"
          min={1}
          max={100}
        />

        <Button type="submit" isLoading={isCreating} className="w-full">
          Create Agent
        </Button>
      </form>
    </Card>
  );
}
```

2. **ToolSelector.tsx**
```typescript
import { useEffect, useState } from 'react';
import { Card, Checkbox, Badge } from '@omrag/ui';
import { useTools } from '../hooks/useTools';

interface ToolSelectorProps {
  selectedTools: string[];
  onSelectionChange: (tools: string[]) => void;
}

export function ToolSelector({ selectedTools, onSelectionChange }: ToolSelectorProps) {
  const { tools, isLoading } = useTools();

  const handleToggle = (toolId: string) => {
    if (selectedTools.includes(toolId)) {
      onSelectionChange(selectedTools.filter(t => t !== toolId));
    } else {
      onSelectionChange([...selectedTools, toolId]);
    }
  };

  if (isLoading) return <div>Loading tools...</div>;

  return (
    <div className="grid grid-cols-2 gap-4">
      {tools?.map((tool) => (
        <Card
          key={tool.id}
          className={`p-4 cursor-pointer transition-colors ${
            selectedTools.includes(tool.id) ? 'border-blue-500 bg-blue-50' : ''
          }`}
          onClick={() => handleToggle(tool.id)}
        >
          <div className="flex items-start gap-3">
            <Checkbox checked={selectedTools.includes(tool.id)} readOnly />
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-1">
                <span className="font-medium">{tool.name}</span>
                <Badge size="sm">{tool.category}</Badge>
              </div>
              <p className="text-sm text-gray-600">{tool.description}</p>
            </div>
          </div>
        </Card>
      ))}
    </div>
  );
}
```

3. **useAgents.ts**
```typescript
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { agentClient } from '@omrag/api-client';

export function useAgents() {
  const queryClient = useQueryClient();

  const { data: agents } = useQuery({
    queryKey: ['agents'],
    queryFn: () => agentClient.listAgents()
  });

  const createAgentMutation = useMutation({
    mutationFn: (agent: AgentConfig) => agentClient.createAgent(agent),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents'] });
    }
  });

  const deployAgentMutation = useMutation({
    mutationFn: (agentId: string) => agentClient.deployAgent(agentId),
    onSuccess: (data, agentId) => {
      queryClient.setQueryData(['agents', agentId, 'deployment'], data);
    }
  });

  const deleteAgentMutation = useMutation({
    mutationFn: (agentId: string) => agentClient.deleteAgent(agentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents'] });
    }
  });

  return {
    agents,
    createAgent: createAgentMutation.mutateAsync,
    deployAgent: deployAgentMutation.mutateAsync,
    deleteAgent: deleteAgentMutation.mutateAsync,
    isCreating: createAgentMutation.isPending,
    isDeploying: deployAgentMutation.isPending
  };
}
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- react-hook-form
- zod

---

#### 14. `@omrag/monitoring`

**Purpose**: System monitoring and health dashboard

**Contents:**
```typescript
// src/components/
- HealthDashboard/
- ServiceStatusCard/
- MetricsChart/
- EventLog/
- AlertsList/

// src/hooks/
- useMonitoring.ts
- useServiceHealth.ts

// src/utils/
- metrics.formatter.ts
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types
- recharts

---

#### 15. `@omrag/admin`

**Purpose**: Admin panel for user and system management

**Contents:**
```typescript
// src/components/
- UserManagement/
- RoleAssignment/
- SystemSettings/
- ServiceConfiguration/

// src/hooks/
- useAdmin.ts
- useUsers.ts

// src/utils/
- admin.utils.ts
```

**Dependencies:**
- @omrag/ui
- @omrag/api-client
- @omrag/types

---

## Phase-by-Phase Breakdown

### Phase 1: Foundation & Infrastructure (Week 1)

**Objectives:**
- Set up monorepo structure
- Configure build tools
- Create core packages
- Establish development workflow

**Components to Build:**

1. **Project Setup**
   - [x] Initialize pnpm workspace
   - [x] Create package structure
   - [x] Configure TypeScript
   - [x] Set up ESLint + Prettier
   - [x] Configure Turborepo

2. **@omrag/types Package**
   - [ ] Create base types (User, ApiResponse, Pagination, etc.)
   - [ ] Define Episode, Plan, Principle models
   - [ ] Create LLM configuration types
   - [ ] Create Agent types
   - [ ] Create Training types
   - [ ] Export all types with proper namespacing

3. **@omrag/utils Package**
   - [ ] Implement retry logic with backoff
   - [ ] Create date/number formatters
   - [ ] Build storage helpers (localStorage wrapper)
   - [ ] Implement debounce/throttle utilities
   - [ ] Create Zod validation schemas

4. **@omrag/api-client Package**
   - [ ] Build BaseApiClient with interceptors
   - [ ] Implement token refresh logic
   - [ ] Create Auth client
   - [ ] Create Planner client
   - [ ] Create Executor client
   - [ ] Create Memory clients (episodic, semantic, working)
   - [ ] Create Embedding client
   - [ ] Create LLM config client (NEW)
   - [ ] Create Training client (NEW)
   - [ ] Create Agent client (NEW)
   - [ ] Create Knowledge Base client (NEW)
   - [ ] Create Monitoring client

5. **@omrag/ui Package**
   - [ ] Set up Tailwind CSS
   - [ ] Create Button component with variants
   - [ ] Create Input component with validation
   - [ ] Create Card component
   - [ ] Create Modal component
   - [ ] Create Dropdown/Select component
   - [ ] Create Table component
   - [ ] Create Progress component
   - [ ] Create Badge component
   - [ ] Create Alert component
   - [ ] Create Spinner/Loading component
   - [ ] Create Toast notification system
   - [ ] Create Tabs component
   - [ ] Create Slider component (for model parameters)
   - [ ] Create Checkbox/Radio components
   - [ ] Build ThemeProvider
   - [ ] Create DashboardLayout component

**Testing:**
- [ ] Unit tests for utils
- [ ] Component tests for @omrag/ui
- [ ] Integration tests for API clients

**Deliverables:**
- Working monorepo with all core packages
- Documented component library with Storybook
- API client library with full type safety

---

### Phase 2: Authentication Module (Week 2)

**Objectives:**
- Build complete authentication flow
- Implement JWT token management
- Create protected routes

**Components to Build:**

1. **@omrag/auth Package**
   - [ ] Create AuthContext
   - [ ] Build useAuth hook
   - [ ] Create LoginForm component
   - [ ] Create RegisterForm component
   - [ ] Create PasswordChangeForm component
   - [ ] Create UserProfile component
   - [ ] Build ProtectedRoute wrapper
   - [ ] Implement token utilities
   - [ ] Create auth validation schemas

2. **Integration**
   - [ ] Connect to Auth Service API
   - [ ] Implement automatic token refresh
   - [ ] Add auth state persistence
   - [ ] Create login/logout flows

**Testing:**
- [ ] Unit tests for auth utilities
- [ ] Component tests for forms
- [ ] E2E tests for login/logout flow

**Deliverables:**
- Complete authentication module
- Protected route system
- User profile management

---

### Phase 3: Task Planning Module (Week 3)

**Objectives:**
- Build task planning interface
- Implement plan creation and visualization
- Connect to Meta-Planner service

**Components to Build:**

1. **@omrag/planner Package**
   - [ ] Create ProblemInput component
   - [ ] Build PlanViewer component
   - [ ] Create SubtaskList component
   - [ ] Build PlanConfidenceMeter component
   - [ ] Create StrategyDisplay component
   - [ ] Implement usePlanner hook
   - [ ] Create usePlanValidation hook
   - [ ] Build plan formatting utilities

2. **@omrag/executor Package**
   - [ ] Create ExecutionTracker component
   - [ ] Build StepProgress component
   - [ ] Create ExecutionResults component
   - [ ] Build ErrorDisplay component
   - [ ] Create TrajectoryViewer component
   - [ ] Implement useExecutor hook
   - [ ] Create useExecutionStatus hook

**Testing:**
- [ ] Component tests for planner UI
- [ ] Integration tests with Meta-Planner API
- [ ] E2E test for plan creation and execution

**Deliverables:**
- Task planning interface
- Execution tracking dashboard
- Real-time progress monitoring

---

### Phase 4: Memory & Search Modules (Week 4)

**Objectives:**
- Build memory exploration interfaces
- Implement search functionality
- Create memory visualization

**Components to Build:**

1. **@omrag/memory Package**
   - [ ] Create EpisodeSearch component
   - [ ] Build EpisodeCard component
   - [ ] Create EpisodeDetail component
   - [ ] Build PrincipleSearch component
   - [ ] Create PrincipleCard component
   - [ ] Build PrincipleDetail component
   - [ ] Create MemoryTimeline component
   - [ ] Build MemoryFilters component
   - [ ] Implement useEpisodes hook
   - [ ] Create usePrinciples hook
   - [ ] Build useMemorySearch hook

2. **@omrag/embeddings Package**
   - [ ] Create DocumentUploader component
   - [ ] Build EmbeddingViewer component
   - [ ] Create SimilaritySearch component
   - [ ] Build CollectionManager component
   - [ ] Create VectorVisualizer component
   - [ ] Implement useEmbeddings hook
   - [ ] Create useVectorStore hook

**Testing:**
- [ ] Component tests for search UI
- [ ] Integration tests with Memory services
- [ ] E2E test for memory exploration

**Deliverables:**
- Memory exploration dashboard
- Document embedding interface
- Semantic search functionality

---

### Phase 5: LLM Configuration Module (Week 5 - NEW)

**Objectives:**
- Build LLM configuration interface
- Allow users to select and configure models
- Implement model testing functionality

**Components to Build:**

1. **@omrag/llm-config Package**
   - [ ] Create LLMProviderSelector component
   - [ ] Build ModelSelector component
   - [ ] Create ModelParametersForm component
   - [ ] Build PromptTemplateEditor component
   - [ ] Create ModelTester component
   - [ ] Build DeploymentManager component
   - [ ] Implement useLLMConfig hook
   - [ ] Create useModels hook
   - [ ] Build useDeployment hook
   - [ ] Create LLM validation utilities

2. **Backend Integration** (if needed)
   - [ ] Create LLM Config Service (Port 8014)
   - [ ] Implement provider abstraction layer
   - [ ] Build model registry
   - [ ] Create deployment management

**Testing:**
- [ ] Component tests for LLM config UI
- [ ] Integration tests with LLM providers
- [ ] E2E test for model configuration

**Deliverables:**
- LLM configuration dashboard
- Model parameter tuning interface
- Model testing and deployment system

---

### Phase 6: Training & Fine-tuning Module (Week 6 - NEW)

**Objectives:**
- Build training dataset upload interface
- Create training job monitoring
- Implement evaluation metrics visualization

**Components to Build:**

1. **@omrag/training Package**
   - [ ] Create DatasetUploader component
   - [ ] Build TrainingConfigForm component
   - [ ] Create TrainingMonitor component
   - [ ] Build ModelVersioning component
   - [ ] Create EvaluationMetrics component
   - [ ] Build HyperparameterTuner component
   - [ ] Implement useTraining hook
   - [ ] Create useDatasets hook
   - [ ] Build useEvaluation hook
   - [ ] Create dataset validation utilities
   - [ ] Build metrics formatting utilities

2. **Backend Integration** (if needed)
   - [ ] Create Training Service (Port 8015)
   - [ ] Implement training job queue
   - [ ] Build model versioning system
   - [ ] Create evaluation pipeline

**Testing:**
- [ ] Component tests for training UI
- [ ] Integration tests with Training service
- [ ] E2E test for training workflow

**Deliverables:**
- Training dataset management
- Real-time training monitoring
- Model evaluation dashboard

---

### Phase 7: Knowledge Base Module (Week 7 - NEW)

**Objectives:**
- Build knowledge base management interface
- Implement bulk document upload
- Create sync status monitoring

**Components to Build:**

1. **@omrag/knowledge-base Package**
   - [ ] Create KnowledgeBaseManager component
   - [ ] Build DocumentBrowser component
   - [ ] Create BulkUploader component
   - [ ] Build SyncStatus component
   - [ ] Create MetadataEditor component
   - [ ] Build CategoryManager component
   - [ ] Implement useKnowledgeBase hook
   - [ ] Create useDocuments hook
   - [ ] Build useSync hook
   - [ ] Create metadata utilities
   - [ ] Build sync utilities

2. **Backend Integration** (if needed)
   - [ ] Create Knowledge Base Service (Port 8016)
   - [ ] Implement batch processing
   - [ ] Build sync queue
   - [ ] Create metadata indexing

**Testing:**
- [ ] Component tests for KB UI
- [ ] Integration tests with Vector Store
- [ ] E2E test for document upload and sync

**Deliverables:**
- Knowledge base management dashboard
- Bulk document upload with progress tracking
- Sync status monitoring

---

### Phase 8: Agent Management Module (Week 8 - NEW)

**Objectives:**
- Build agent creation interface
- Implement tool selection and configuration
- Create agent deployment system

**Components to Build:**

1. **@omrag/agents Package**
   - [ ] Create AgentBuilder component
   - [ ] Build AgentList component
   - [ ] Create AgentCard component
   - [ ] Build ToolSelector component
   - [ ] Create AgentPerformance component
   - [ ] Build AgentDeployment component
   - [ ] Implement useAgents hook
   - [ ] Create useTools hook
   - [ ] Build useAgentMetrics hook
   - [ ] Create agent validation utilities
   - [ ] Build tool utilities

2. **Backend Integration** (if needed)
   - [ ] Create Agent Management Service (Port 8017)
   - [ ] Implement agent registry
   - [ ] Build deployment pipeline
   - [ ] Create performance monitoring

**Testing:**
- [ ] Component tests for agent builder
- [ ] Integration tests with Executor service
- [ ] E2E test for agent creation and deployment

**Deliverables:**
- Visual agent builder
- Agent deployment dashboard
- Performance analytics

---

### Phase 9: Monitoring & Admin Modules (Week 9)

**Objectives:**
- Build system monitoring dashboard
- Create admin panel for user management
- Implement service health monitoring

**Components to Build:**

1. **@omrag/monitoring Package**
   - [ ] Create HealthDashboard component
   - [ ] Build ServiceStatusCard component
   - [ ] Create MetricsChart component
   - [ ] Build EventLog component
   - [ ] Create AlertsList component
   - [ ] Implement useMonitoring hook
   - [ ] Create useServiceHealth hook

2. **@omrag/admin Package**
   - [ ] Create UserManagement component
   - [ ] Build RoleAssignment component
   - [ ] Create SystemSettings component
   - [ ] Build ServiceConfiguration component
   - [ ] Implement useAdmin hook
   - [ ] Create useUsers hook

**Testing:**
- [ ] Component tests for monitoring UI
- [ ] Integration tests with Monitoring service
- [ ] E2E test for admin workflows

**Deliverables:**
- Real-time monitoring dashboard
- Admin panel for system management
- User and role management

---

### Phase 10: Main Application (Week 10)

**Objectives:**
- Build main Next.js application
- Integrate all modules
- Create routing and navigation

**Components to Build:**

1. **apps/web (Next.js App)**
   - [ ] Set up Next.js 14 with App Router
   - [ ] Create layout components
   - [ ] Build navigation system
   - [ ] Create page routes:
     - /login
     - /register
     - /dashboard
     - /planner
     - /executor
     - /memory
     - /embeddings
     - /llm-config (NEW)
     - /training (NEW)
     - /knowledge-base (NEW)
     - /agents (NEW)
     - /monitoring
     - /admin
     - /profile
   - [ ] Implement routing guards
   - [ ] Create global providers
   - [ ] Build error boundaries

2. **Integration**
   - [ ] Connect all feature modules
   - [ ] Set up global state management
   - [ ] Configure API clients
   - [ ] Implement theme system

**Testing:**
- [ ] E2E tests for all user flows
- [ ] Performance testing
- [ ] Accessibility testing

**Deliverables:**
- Complete web application
- Integrated dashboard
- Production-ready build

---

### Phase 11: Polish & Optimization (Week 11)

**Objectives:**
- Optimize performance
- Add animations and transitions
- Improve UX/UI

**Tasks:**
- [ ] Code splitting and lazy loading
- [ ] Image optimization
- [ ] Bundle size optimization
- [ ] Add loading skeletons
- [ ] Implement smooth transitions (Framer Motion)
- [ ] Add keyboard shortcuts
- [ ] Improve accessibility (ARIA labels, focus management)
- [ ] Add dark mode support
- [ ] Create onboarding flow
- [ ] Build help documentation

**Deliverables:**
- Optimized application with <3s load time
- Polished UI with animations
- Comprehensive accessibility support

---

### Phase 12: Testing & Documentation (Week 12)

**Objectives:**
- Achieve >90% test coverage
- Create comprehensive documentation
- Set up CI/CD pipeline

**Tasks:**
- [ ] Write unit tests for all utilities
- [ ] Create component tests for all UI components
- [ ] Build integration tests for all API clients
- [ ] Implement E2E tests for critical user flows
- [ ] Generate API documentation
- [ ] Create user guide
- [ ] Build developer documentation
- [ ] Set up GitHub Actions for CI/CD
- [ ] Configure automated deployments

**Deliverables:**
- >90% test coverage
- Complete documentation
- Automated CI/CD pipeline

---

## Integration Points

### Backend Services Required (NEW)

Based on the frontend modules, we need to create these additional backend services:

1. **LLM Configuration Service** (Port 8014)
   - Endpoint: `/api/v1/llm/providers` - List LLM providers
   - Endpoint: `/api/v1/llm/providers/{provider}/models` - List models
   - Endpoint: `/api/v1/llm/config` - Get/update user config
   - Endpoint: `/api/v1/llm/deploy` - Deploy model configuration
   - Endpoint: `/api/v1/llm/test` - Test configuration

2. **Training Service** (Port 8015)
   - Endpoint: `/api/v1/training/datasets` - Upload/manage datasets
   - Endpoint: `/api/v1/training/start` - Start training job
   - Endpoint: `/api/v1/training/status/{job_id}` - Get training status
   - Endpoint: `/api/v1/training/metrics/{job_id}` - Get metrics
   - Endpoint: `/api/v1/training/models` - List trained models

3. **Knowledge Base Service** (Port 8016)
   - Endpoint: `/api/v1/kb/documents` - Upload/manage documents
   - Endpoint: `/api/v1/kb/sync` - Trigger sync
   - Endpoint: `/api/v1/kb/stats` - Get statistics
   - Endpoint: `/api/v1/kb/categories` - Manage categories

4. **Agent Management Service** (Port 8017)
   - Endpoint: `/api/v1/agents` - CRUD operations for agents
   - Endpoint: `/api/v1/agents/{id}/deploy` - Deploy agent
   - Endpoint: `/api/v1/agents/{id}/metrics` - Get performance metrics
   - Endpoint: `/api/v1/tools` - List available tools

### Data Flow

```
Frontend Request
    ↓
@omrag/api-client
    ↓
Backend Service
    ↓
Database/Vector Store
    ↓
Response
    ↓
React Query Cache
    ↓
Component Re-render
```

---

## Development Roadmap

### Timeline Summary

| Week | Phase | Focus | Status |
|------|-------|-------|--------|
| 1 | Foundation | Core packages, types, utils | Pending |
| 2 | Auth | Authentication flow | Pending |
| 3 | Planning | Task planning & execution | Pending |
| 4 | Memory | Memory exploration & search | Pending |
| 5 | LLM Config | Model configuration | Pending |
| 6 | Training | Training & fine-tuning | Pending |
| 7 | Knowledge Base | Document management | Pending |
| 8 | Agents | Agent creation & deployment | Pending |
| 9 | Monitoring/Admin | System management | Pending |
| 10 | Integration | Main application | Pending |
| 11 | Polish | Optimization & UX | Pending |
| 12 | Testing | Testing & docs | Pending |

### Dependencies

```
Phase 1 (Foundation)
    ↓
Phase 2 (Auth) ← Must complete first
    ↓
Phase 3-9 (Features) ← Can be done in parallel
    ↓
Phase 10 (Integration) ← Requires all feature modules
    ↓
Phase 11-12 (Polish & Testing)
```

---

## Conclusion

This architecture provides a **fully modular, scalable frontend system** that:

✅ Maintains low coupling between modules
✅ Allows independent development of features
✅ Supports LLM configuration and deployment
✅ Enables training and fine-tuning workflows
✅ Provides knowledge base management
✅ Facilitates agent creation and deployment
✅ Follows best practices for TypeScript/React development
✅ Achieves high testability and maintainability

Each module is a **standalone package** that can be:
- Developed independently
- Tested in isolation
- Published to npm registry
- Versioned separately
- Reused across projects

The monorepo structure with pnpm workspaces ensures:
- Fast installation
- Efficient dependency management
- Shared build cache
- Easy cross-package imports

---

**Next Steps:**
1. Review this architecture and provide feedback
2. Clarify any requirements for LLM config, training, or agents
3. Begin Phase 1 implementation
4. Set up backend services for new modules (Ports 8014-8017)

**Document Version:** 1.0.0
**Last Updated:** November 25, 2025

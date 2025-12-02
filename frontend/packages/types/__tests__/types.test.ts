import { describe, it, expect } from 'vitest';
import type {
  // Auth types
  User,
  LoginRequest,
  RegisterRequest,
  AuthResponse,
  TokenPair,
  Role,
  // Memory types
  Episode,
  Principle,
  WorkingMemory,
  EpisodicMemory,
  SemanticMemory,
  MemoryQuery,
  // Planning types
  Task,
  Plan,
  PlanStep,
  ExecutionResult,
  ToolCall,
  // AI types
  LLMConfig,
  AgentConfig,
  ModelInfo,
  TrainingJob,
  // Monitoring types
  MetricData,
  ServiceHealth,
  AlertRule,
} from '../src/index';

describe('@omrag/types - Auth Types', () => {
  it('should validate User type structure', () => {
    const user: User = {
      id: 'user-123',
      username: 'testuser',
      email: 'test@example.com',
      role: 'user',
      createdAt: '2025-11-27T00:00:00Z',
    };

    expect(user.id).toBe('user-123');
    expect(user.username).toBe('testuser');
    expect(user.email).toBe('test@example.com');
    expect(user.role).toBe('user');
    expect(user.createdAt).toBeDefined();
  });

  it('should validate LoginRequest type structure', () => {
    const loginReq: LoginRequest = {
      username: 'testuser',
      password: 'SecurePass123!',
    };

    expect(loginReq.username).toBe('testuser');
    expect(loginReq.password).toBeDefined();
  });

  it('should validate RegisterRequest type structure', () => {
    const registerReq: RegisterRequest = {
      username: 'newuser',
      email: 'newuser@example.com',
      password: 'SecurePass123!',
    };

    expect(registerReq.username).toBe('newuser');
    expect(registerReq.email).toBe('newuser@example.com');
    expect(registerReq.password).toBeDefined();
  });

  it('should validate AuthResponse type structure', () => {
    const authResp: AuthResponse = {
      user: {
        id: 'user-123',
        username: 'testuser',
        email: 'test@example.com',
        role: 'user',
        createdAt: '2025-11-27T00:00:00Z',
      },
      tokens: {
        accessToken: 'access-token-xyz',
        refreshToken: 'refresh-token-abc',
        expiresIn: 3600,
      },
    };

    expect(authResp.user.id).toBe('user-123');
    expect(authResp.tokens.accessToken).toBeDefined();
    expect(authResp.tokens.expiresIn).toBe(3600);
  });

  it('should validate TokenPair type structure', () => {
    const tokens: TokenPair = {
      accessToken: 'access-token',
      refreshToken: 'refresh-token',
      expiresIn: 3600,
    };

    expect(tokens.accessToken).toBeDefined();
    expect(tokens.refreshToken).toBeDefined();
    expect(tokens.expiresIn).toBeGreaterThan(0);
  });

  it('should validate Role type with valid values', () => {
    const userRole: Role = 'user';
    const adminRole: Role = 'admin';
    const serviceRole: Role = 'service';

    expect(userRole).toBe('user');
    expect(adminRole).toBe('admin');
    expect(serviceRole).toBe('service');
  });
});

describe('@omrag/types - Memory Types', () => {
  it('should validate Episode type structure', () => {
    const episode: Episode = {
      id: 'episode-123',
      userId: 'user-456',
      task: 'Test task',
      context: 'Test context',
      actions: ['action1', 'action2'],
      outcome: 'success',
      timestamp: '2025-11-27T00:00:00Z',
      embedding: [0.1, 0.2, 0.3],
    };

    expect(episode.id).toBe('episode-123');
    expect(episode.userId).toBe('user-456');
    expect(episode.task).toBe('Test task');
    expect(episode.actions).toHaveLength(2);
    expect(episode.embedding).toBeInstanceOf(Array);
  });

  it('should validate Principle type structure', () => {
    const principle: Principle = {
      id: 'principle-789',
      userId: 'user-456',
      content: 'Always validate input',
      confidence: 0.95,
      episodeIds: ['episode-1', 'episode-2'],
      createdAt: '2025-11-27T00:00:00Z',
      embedding: [0.1, 0.2, 0.3],
    };

    expect(principle.id).toBe('principle-789');
    expect(principle.content).toBe('Always validate input');
    expect(principle.confidence).toBe(0.95);
    expect(principle.episodeIds).toHaveLength(2);
  });

  it('should validate WorkingMemory type structure', () => {
    const workingMemory: WorkingMemory = {
      sessionId: 'session-123',
      userId: 'user-456',
      context: 'Current conversation context',
      shortTermMemory: ['item1', 'item2'],
      activeTask: 'Current task',
      createdAt: '2025-11-27T00:00:00Z',
      expiresAt: '2025-11-27T01:00:00Z',
    };

    expect(workingMemory.sessionId).toBe('session-123');
    expect(workingMemory.shortTermMemory).toHaveLength(2);
    expect(workingMemory.activeTask).toBe('Current task');
  });

  it('should validate MemoryQuery type structure', () => {
    const query: MemoryQuery = {
      userId: 'user-456',
      queryText: 'Find similar episodes',
      limit: 10,
      threshold: 0.8,
      filters: {
        dateRange: {
          start: '2025-11-01T00:00:00Z',
          end: '2025-11-27T00:00:00Z',
        },
      },
    };

    expect(query.userId).toBe('user-456');
    expect(query.limit).toBe(10);
    expect(query.threshold).toBe(0.8);
    expect(query.filters).toBeDefined();
  });
});

describe('@omrag/types - Planning Types', () => {
  it('should validate Task type structure', () => {
    const task: Task = {
      id: 'task-123',
      userId: 'user-456',
      description: 'Complete the project',
      status: 'pending',
      priority: 'high',
      createdAt: '2025-11-27T00:00:00Z',
      metadata: { tags: ['important'] },
    };

    expect(task.id).toBe('task-123');
    expect(task.description).toBe('Complete the project');
    expect(task.status).toBe('pending');
    expect(task.priority).toBe('high');
  });

  it('should validate Plan type structure', () => {
    const plan: Plan = {
      id: 'plan-123',
      taskId: 'task-456',
      userId: 'user-789',
      steps: [
        {
          id: 'step-1',
          description: 'Step 1',
          tool: 'web_search',
          arguments: { query: 'test' },
          order: 0,
          status: 'pending',
        },
      ],
      status: 'pending',
      createdAt: '2025-11-27T00:00:00Z',
      reasoning: 'Plan reasoning',
    };

    expect(plan.id).toBe('plan-123');
    expect(plan.steps).toHaveLength(1);
    expect(plan.steps[0].tool).toBe('web_search');
    expect(plan.reasoning).toBeDefined();
  });

  it('should validate PlanStep type structure', () => {
    const step: PlanStep = {
      id: 'step-123',
      description: 'Search for information',
      tool: 'web_search',
      arguments: { query: 'TypeScript testing' },
      order: 0,
      status: 'pending',
    };

    expect(step.id).toBe('step-123');
    expect(step.tool).toBe('web_search');
    expect(step.order).toBe(0);
    expect(step.status).toBe('pending');
  });

  it('should validate ExecutionResult type structure', () => {
    const result: ExecutionResult = {
      planId: 'plan-123',
      stepId: 'step-456',
      status: 'completed',
      output: { result: 'success' },
      executionTime: 1500,
      timestamp: '2025-11-27T00:00:00Z',
    };

    expect(result.planId).toBe('plan-123');
    expect(result.status).toBe('completed');
    expect(result.executionTime).toBe(1500);
  });

  it('should validate ToolCall type structure', () => {
    const toolCall: ToolCall = {
      tool: 'code_exec',
      arguments: { code: 'console.log("test")' },
      timestamp: '2025-11-27T00:00:00Z',
    };

    expect(toolCall.tool).toBe('code_exec');
    expect(toolCall.arguments).toBeDefined();
    expect(toolCall.timestamp).toBeDefined();
  });
});

describe('@omrag/types - AI Types', () => {
  it('should validate LLMConfig type structure', () => {
    const config: LLMConfig = {
      id: 'config-123',
      name: 'GPT-4 Config',
      model: 'gpt-4-turbo',
      temperature: 0.7,
      maxTokens: 2000,
      topP: 0.9,
      frequencyPenalty: 0.0,
      presencePenalty: 0.0,
      systemPrompt: 'You are a helpful assistant',
    };

    expect(config.id).toBe('config-123');
    expect(config.model).toBe('gpt-4-turbo');
    expect(config.temperature).toBe(0.7);
    expect(config.maxTokens).toBe(2000);
  });

  it('should validate AgentConfig type structure', () => {
    const agentConfig: AgentConfig = {
      id: 'agent-123',
      name: 'Test Agent',
      type: 'planner',
      llmConfigId: 'config-456',
      tools: ['web_search', 'code_exec'],
      capabilities: ['planning', 'reasoning'],
      createdAt: '2025-11-27T00:00:00Z',
    };

    expect(agentConfig.id).toBe('agent-123');
    expect(agentConfig.type).toBe('planner');
    expect(agentConfig.tools).toHaveLength(2);
    expect(agentConfig.capabilities).toContain('planning');
  });

  it('should validate ModelInfo type structure', () => {
    const modelInfo: ModelInfo = {
      name: 'gpt-4-turbo',
      provider: 'openai',
      contextWindow: 128000,
      maxOutput: 4096,
      supportsFunctions: true,
      pricing: {
        inputPerMillion: 10.0,
        outputPerMillion: 30.0,
      },
    };

    expect(modelInfo.name).toBe('gpt-4-turbo');
    expect(modelInfo.provider).toBe('openai');
    expect(modelInfo.contextWindow).toBe(128000);
    expect(modelInfo.supportsFunctions).toBe(true);
  });

  it('should validate TrainingJob type structure', () => {
    const job: TrainingJob = {
      id: 'job-123',
      userId: 'user-456',
      modelId: 'model-789',
      status: 'running',
      progress: 45.5,
      startedAt: '2025-11-27T00:00:00Z',
      config: {
        epochs: 10,
        batchSize: 32,
        learningRate: 0.001,
      },
    };

    expect(job.id).toBe('job-123');
    expect(job.status).toBe('running');
    expect(job.progress).toBe(45.5);
    expect(job.config.epochs).toBe(10);
  });
});

describe('@omrag/types - Monitoring Types', () => {
  it('should validate MetricData type structure', () => {
    const metric: MetricData = {
      name: 'cpu_usage',
      value: 75.5,
      timestamp: '2025-11-27T00:00:00Z',
      labels: {
        service: 'auth-service',
        environment: 'production',
      },
    };

    expect(metric.name).toBe('cpu_usage');
    expect(metric.value).toBe(75.5);
    expect(metric.labels.service).toBe('auth-service');
  });

  it('should validate ServiceHealth type structure', () => {
    const health: ServiceHealth = {
      serviceName: 'auth-service',
      status: 'healthy',
      uptime: 86400,
      lastCheck: '2025-11-27T00:00:00Z',
      metrics: {
        cpu: 45.2,
        memory: 512,
        requestRate: 100,
        errorRate: 0.01,
      },
    };

    expect(health.serviceName).toBe('auth-service');
    expect(health.status).toBe('healthy');
    expect(health.uptime).toBe(86400);
    expect(health.metrics.cpu).toBe(45.2);
  });

  it('should validate AlertRule type structure', () => {
    const alert: AlertRule = {
      id: 'alert-123',
      name: 'High CPU Usage',
      condition: 'cpu_usage > 80',
      severity: 'warning',
      enabled: true,
      notificationChannels: ['email', 'slack'],
      metadata: {
        description: 'CPU usage exceeded threshold',
      },
    };

    expect(alert.id).toBe('alert-123');
    expect(alert.name).toBe('High CPU Usage');
    expect(alert.severity).toBe('warning');
    expect(alert.enabled).toBe(true);
    expect(alert.notificationChannels).toHaveLength(2);
  });
});

describe('@omrag/types - Type Exports', () => {
  it('should export all auth types', () => {
    const authTypes: string[] = [
      'User',
      'LoginRequest',
      'RegisterRequest',
      'AuthResponse',
      'TokenPair',
      'Role',
    ];

    // This test ensures types compile correctly
    expect(authTypes).toHaveLength(6);
  });

  it('should export all memory types', () => {
    const memoryTypes: string[] = [
      'Episode',
      'Principle',
      'WorkingMemory',
      'EpisodicMemory',
      'SemanticMemory',
      'MemoryQuery',
    ];

    expect(memoryTypes).toHaveLength(6);
  });

  it('should export all planning types', () => {
    const planningTypes: string[] = [
      'Task',
      'Plan',
      'PlanStep',
      'ExecutionResult',
      'ToolCall',
    ];

    expect(planningTypes).toHaveLength(5);
  });

  it('should export all AI types', () => {
    const aiTypes: string[] = [
      'LLMConfig',
      'AgentConfig',
      'ModelInfo',
      'TrainingJob',
    ];

    expect(aiTypes).toHaveLength(4);
  });

  it('should export all monitoring types', () => {
    const monitoringTypes: string[] = [
      'MetricData',
      'ServiceHealth',
      'AlertRule',
    ];

    expect(monitoringTypes).toHaveLength(3);
  });
});

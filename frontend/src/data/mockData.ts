export type ScanState = 'idle' | 'scanning' | 'complete';

export const SCAN_STEPS = [
  'Scanning Repo',
  'Extracting APIs',
  'Detecting Services',
  'Discovering Capabilities',
  'Product DNA',
  'Decision Intelligence',
];

export const REPO_NODES = [
  { id: 'auth', label: 'Auth', x: 50, y: 20, deps: ['billing', 'analytics'], consumers: ['api-gateway'], evidence: ['src/auth/jwt.ts', 'src/middleware/auth.ts'], productForm: 'Authentication-as-a-Service' },
  { id: 'billing', label: 'Billing', x: 20, y: 50, deps: ['payments'], consumers: ['auth', 'notifications'], evidence: ['src/billing/stripe.ts', 'src/models/subscription.ts'], productForm: 'Billing API' },
  { id: 'analytics', label: 'Analytics', x: 80, y: 50, deps: [], consumers: ['auth', 'inventory'], evidence: ['src/analytics/events.ts'], productForm: 'Analytics SDK' },
  { id: 'inventory', label: 'Inventory', x: 35, y: 80, deps: ['database'], consumers: ['notifications'], evidence: ['src/inventory/stock.ts'], productForm: 'Inventory Microservice' },
  { id: 'notifications', label: 'Notifications', x: 65, y: 80, deps: ['queue'], consumers: [], evidence: ['src/notifications/email.ts', 'src/notifications/push.ts'], productForm: 'Notification Hub' },
  { id: 'api-gateway', label: 'API Gateway', x: 50, y: 50, deps: ['auth'], consumers: [], evidence: ['src/routes/index.ts'], productForm: 'Platform Gateway' },
  { id: 'database', label: 'Database', x: 10, y: 80, deps: [], consumers: ['inventory'], evidence: ['prisma/schema.prisma'], productForm: 'Data Layer' },
  { id: 'payments', label: 'Payments', x: 5, y: 35, deps: [], consumers: ['billing'], evidence: ['src/payments/webhook.ts'], productForm: 'Payment Processor' },
  { id: 'queue', label: 'Message Queue', x: 90, y: 75, deps: [], consumers: ['notifications'], evidence: ['src/queue/redis.ts'], productForm: 'Event Bus' },
];

export const REPO_EDGES = [
  { from: 'auth', to: 'billing' }, { from: 'auth', to: 'analytics' }, { from: 'billing', to: 'payments' },
  { from: 'api-gateway', to: 'auth' }, { from: 'inventory', to: 'database' }, { from: 'notifications', to: 'queue' },
  { from: 'analytics', to: 'inventory' }, { from: 'auth', to: 'notifications' },
];

export const CAPABILITIES = [
  { id: '1', name: 'Authentication', confidence: 94, evidenceCount: 12, businessValue: 'High', readiness: 'Production', coupling: 'Low', icon: 'shield' },
  { id: '2', name: 'Billing & Subscriptions', confidence: 88, evidenceCount: 9, businessValue: 'High', readiness: 'Staging', coupling: 'Medium', icon: 'credit-card' },
  { id: '3', name: 'Inventory Management', confidence: 76, evidenceCount: 7, businessValue: 'Medium', readiness: 'Development', coupling: 'High', icon: 'package' },
  { id: '4', name: 'Notifications', confidence: 91, evidenceCount: 8, businessValue: 'High', readiness: 'Production', coupling: 'Low', icon: 'bell' },
  { id: '5', name: 'Analytics & Events', confidence: 82, evidenceCount: 6, businessValue: 'Medium', readiness: 'Staging', coupling: 'Medium', icon: 'bar-chart' },
  { id: '6', name: 'Payment Processing', confidence: 85, evidenceCount: 5, businessValue: 'High', readiness: 'Production', coupling: 'Low', icon: 'wallet' },
];

export const PRODUCT_DNA_RADAR = [
  { dimension: 'Technical Readiness', value: 88, fullMark: 100 },
  { dimension: 'Business Value', value: 92, fullMark: 100 },
  { dimension: 'Security', value: 85, fullMark: 100 },
  { dimension: 'Maintainability', value: 78, fullMark: 100 },
  { dimension: 'Reusability', value: 91, fullMark: 100 },
  { dimension: 'Scalability', value: 84, fullMark: 100 },
  { dimension: 'Extraction Effort', value: 35, fullMark: 100 },
  { dimension: 'Market Opportunity', value: 89, fullMark: 100 },
];

export const EVIDENCE_MODULES = [
  {
    capability: 'Authentication',
    confidence: 94,
    assumption: 'JWT middleware detected across 12 route handlers with consistent token validation.',
    items: [
      { type: 'class', name: 'AuthService', file: 'src/auth/AuthService.ts', line: 14 },
      { type: 'function', name: 'validateToken()', file: 'src/middleware/auth.ts', line: 28 },
      { type: 'route', name: 'POST /api/auth/login', file: 'src/routes/auth.ts', line: 12 },
      { type: 'import', name: 'jsonwebtoken', file: 'src/auth/jwt.ts', line: 1 },
    ],
  },
  {
    capability: 'Billing',
    confidence: 88,
    assumption: 'Stripe integration with subscription lifecycle hooks and webhook handlers.',
    items: [
      { type: 'class', name: 'BillingController', file: 'src/billing/controller.ts', line: 8 },
      { type: 'function', name: 'createSubscription()', file: 'src/billing/stripe.ts', line: 45 },
      { type: 'route', name: 'POST /api/billing/webhook', file: 'src/routes/billing.ts', line: 22 },
    ],
  },
  {
    capability: 'Notifications',
    confidence: 91,
    assumption: 'Multi-channel notification dispatch with queue-backed async delivery.',
    items: [
      { type: 'class', name: 'NotificationService', file: 'src/notifications/service.ts', line: 6 },
      { type: 'function', name: 'sendEmail()', file: 'src/notifications/email.ts', line: 18 },
      { type: 'function', name: 'sendPush()', file: 'src/notifications/push.ts', line: 31 },
    ],
  },
];

export const DECISION_SCORECARD = {
  canProductize: { score: 87, verdict: 'Yes', detail: 'Auth module is well-isolated with clear API boundaries and minimal external coupling.' },
  shouldProductize: { score: 92, verdict: 'Strong Yes', detail: 'High market demand for auth-as-a-service; existing implementation covers 80% of MVP requirements.' },
  why: 'Authentication is a universal need. Your implementation includes OAuth2, JWT, RBAC, and session management — all enterprise-grade patterns.',
  bestFormFactor: 'Authentication-as-a-Service (API + SDK)',
  risks: ['Token rotation complexity', 'Multi-tenant isolation gaps', 'Rate limiting not implemented'],
  engineeringEffort: '6-8 weeks',
  timeline: 'Q2 2026 launch feasible',
};

export const ROADMAP_WEEKS = [
  { week: 1, title: 'Decouple Modules', tasks: ['Extract auth into standalone package', 'Define module boundaries', 'Remove circular dependencies'], status: 'complete' as const },
  { week: 2, title: 'Define API Contracts', tasks: ['OpenAPI spec generation', 'Versioning strategy', 'SDK prototype'], status: 'complete' as const },
  { week: 3, title: 'Security Hardening', tasks: ['Penetration testing', 'Rate limiting', 'Audit logging'], status: 'active' as const },
  { week: 4, title: 'Deploy Service', tasks: ['Containerize auth service', 'CI/CD pipeline', 'Staging deployment'], status: 'pending' as const },
  { week: 5, title: 'Beta Launch', tasks: ['Developer documentation', 'Beta customer onboarding', 'Feedback loop'], status: 'pending' as const },
  { week: 6, title: 'GA Release', tasks: ['Production deployment', 'Monitoring dashboards', 'SLA definition'], status: 'pending' as const },
];

export const EXECUTIVE_REPORT = {
  title: 'Software Asset Transformation Report',
  subtitle: 'Authentication Module → Authentication-as-a-Service',
  date: 'July 25, 2026',
  executiveSummary: 'Analysis of the target repository reveals a production-grade authentication subsystem with 94% confidence scoring. The module demonstrates strong technical readiness (88/100), high business value (92/100), and low extraction effort relative to market opportunity. We recommend proceeding with a 6-week transformation roadmap to productize as an API-first authentication service.',
  keyFindings: [
    '12 evidence files confirm JWT-based auth with OAuth2 support',
    'Module coupling score of 23% — well below the 40% productization threshold',
    'Estimated addressable market: $2.4B auth-as-a-service segment',
    'Competitive positioning: mid-market developer tools with enterprise security',
  ],
  recommendations: [
    'Prioritize API contract definition in Week 2 to enable parallel SDK development',
    'Implement multi-tenant isolation before beta launch',
    'Target developer community channels for initial GTM',
  ],
  metrics: {
    apis: 47,
    files: 1243,
    capabilities: 6,
    products: 3,
    avgReadiness: 86,
    confidence: 91,
  },
};

export const METRICS_TREND = [
  { month: 'Jan', readiness: 72, confidence: 68 },
  { month: 'Feb', readiness: 76, confidence: 74 },
  { month: 'Mar', readiness: 79, confidence: 78 },
  { month: 'Apr', readiness: 82, confidence: 83 },
  { month: 'May', readiness: 84, confidence: 87 },
  { month: 'Jun', readiness: 86, confidence: 91 },
];

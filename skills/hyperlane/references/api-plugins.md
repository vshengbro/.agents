# Hyperlane plugin public API

> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

This inventory was checked against the crate-root `pub use` trees and public initialization signatures at this SHA. It lists public root exports and primary constructors/accessors; methods on the listed types remain part of the API. Attachment rules and ordering live in [plugins](plugins.md).

## Attachment contract

- 33 attribute plugins submit `HookType` values to `inventory`; `#[hyperlane(server: Server)]` or explicit `Server::handle_hook` installs them.
- Seven crates are explicit helpers: `env`, `mq`, `negotiate`, `scheduler`, `shutdown`, `sse`, and `websocket`.
- Successful `OnceLock` initialization returns the first installed value. Fallible initializers may validate before checking the singleton.

### hyperlane-plugin-audit

Source: `plugin/audit/src/`.

Public initialization:

- `pub fn init(config: AuditConfig) -> &'static Self`
- `pub fn init_with_sink(config: AuditConfig, sink: Arc<dyn AuditSink>) -> &'static Self`

Public root exports:

`ATTR_AUDIT_START`, `ATTR_AUDIT_ACTOR`, `ATTR_AUDIT_ACTION`, `DEFAULT_AUDIT_CAPACITY`, `AUDIT_GENESIS_HASH`, `REDACTED_VALUE`, `ANONYMOUS_ACTOR`, `DEFAULT_REQUEST_ID_HEADER`, `compute_record_hash`, `verify_audit_chain`, `set_audit_actor`, `set_audit_action`, `AuditRecord`, `InMemoryAuditSink`, `AuditConfig`, `AuditPlugin`, `AuditRequestHook`, `AuditResponseHook`, `AuditSink`

### hyperlane-plugin-auth

Source: `plugin/auth/src/`.

Public initialization:

- `pub fn init(config: AuthConfig, authenticator: Arc<dyn Authenticator>) -> &'static Self`

Public root exports:

`ATTR_AUTH_PRINCIPAL`, `DEFAULT_WWW_AUTHENTICATE`, `DEFAULT_JWT_LEEWAY_SECS`, `JWT_ALG_HS256`, `JWT_TYP_JWT`, `AuthScheme`, `AuthError`, `auth_now_secs`, `sha256`, `hmac_sha256`, `constant_time_eq`, `base64url_encode`, `base64url_decode`, `base64_decode`, `JwtHeader`, `JwtClaims`, `JwtCodec`, `AuthPrincipal`, `JwtAuthenticator`, `ApiKeyAuthenticator`, `BasicAuthenticator`, `CompositeAuthenticator`, `AuthConfig`, `AuthPlugin`, `AuthHook`, `Authenticator`, `AuthFuture`

### hyperlane-plugin-body-limit

Source: `plugin/body_limit/src/`.

Public initialization:

- `pub fn init(config: BodyLimitConfig) -> &'static Self`

Public root exports:

`DEFAULT_MAX_BODY_BYTES`, `DEFAULT_REJECT_CONTENT_TYPE`, `DEFAULT_REJECT_BODY`, `BodyLimitDecision`, `PrefixBodyLimit`, `MimeBodyLimit`, `BodyLimitConfig`, `BodyLimitPlugin`, `BodyLimitHook`

### hyperlane-plugin-cache

Source: `plugin/cache/src/`.

Public initialization:

- `pub fn init(config: CacheConfig) -> &'static Self`
- `pub fn init_with_store(config: CacheConfig, store: Arc<dyn CacheStore>) -> &'static Self`

Public root exports:

`HEADER_X_CACHE`, `X_CACHE_HIT`, `X_CACHE_MISS`, `X_CACHE_BYPASS`, `DEFAULT_CACHE_TTL_MS`, `DEFAULT_CACHE_MAX_ENTRIES`, `DEFAULT_CACHE_MAX_BYTES`, `DEFAULT_CACHE_MAX_ENTRY_BYTES`, `CachedValue`, `CacheConfig`, `ShardedMemoryCache`, `CachePlugin`, `CacheRequestHook`, `CacheResponseHook`, `CacheStore`, `CacheFuture`

### hyperlane-plugin-canary

Source: `plugin/canary/src/`.

Public initialization:

- `pub fn init(config: CanaryConfig) -> &'static Self`

Public root exports:

`ATTR_CANARY_DECISION`, `BASIS_POINTS_MAX`, `DEFAULT_STICKY_HEADER`, `DEFAULT_OVERRIDE_HEADER`, `DEFAULT_VARIANT_HEADER`, `bucket_basis_points`, `VariantWeight`, `ExperimentRule`, `CanaryDecision`, `CanaryConfig`, `CanaryPlugin`, `CanaryRequestHook`, `CanaryResponseHook`

### hyperlane-plugin-circuit-breaker

Source: `plugin/circuit_breaker/src/`.

Public initialization:

- `pub fn init(config: CircuitBreakerConfig) -> &'static Self`

Public root exports:

`ATTR_CIRCUIT_BREAKER_TOKEN`, `DEFAULT_FAILURE_RATE_THRESHOLD`, `DEFAULT_MINIMUM_REQUESTS`, `DEFAULT_WINDOW_MS`, `DEFAULT_BUCKET_COUNT`, `DEFAULT_OPEN_DURATION_MS`, `DEFAULT_HALF_OPEN_MAX_PROBES`, `DEFAULT_HALF_OPEN_SUCCESS_THRESHOLD`, `DEFAULT_RETRY_AFTER_SECS`, `DEFAULT_OPEN_BODY`, `DEFAULT_OPEN_CONTENT_TYPE`, `CircuitState`, `BreakerPermit`, `BreakerRule`, `CircuitBreakerConfig`, `HalfOpenProbeGuard`, `BreakerSnapshot`, `CircuitBreakerEngine`, `CircuitBreakerPlugin`, `CircuitBreakerRequestHook`, `CircuitBreakerResponseHook`, `FailureStatusPredicate`

### hyperlane-plugin-compression

Source: `plugin/compression/src/`.

Public initialization:

- `pub fn init(config: CompressionConfig) -> &'static Self`

Public root exports:

`DEFAULT_MIN_COMPRESS_BYTES`, `DEFAULT_MAX_DECOMPRESSED_BYTES`, `DEFAULT_DECODE_BUFFER_SIZE`, `DEFAULT_ERROR_CONTENT_TYPE`, `DEFAULT_UNSUPPORTED_ENCODING_BODY`, `DEFAULT_DECOMPRESS_LIMIT_BODY`, `CompressionConfig`, `CompressionPlugin`, `CompressionRequestHook`, `CompressionResponseHook`

### hyperlane-plugin-concurrency

Source: `plugin/concurrency/src/`.

Public initialization:

- `pub fn init(config: ConcurrencyConfig) -> &'static Self`

Public root exports:

`ATTR_CONCURRENCY_PERMIT`, `DEFAULT_MAX_IN_FLIGHT`, `DEFAULT_RETRY_AFTER_SECS`, `DEFAULT_SHED_BODY`, `DEFAULT_SHED_CONTENT_TYPE`, `DEFAULT_ADAPTIVE_TARGET_LATENCY_MS`, `ShedReason`, `PrefixConcurrencyLimit`, `AdaptiveShedConfig`, `ConcurrencyConfig`, `ConcurrencyLimiter`, `ConcurrencyPermit`, `ConcurrencySnapshot`, `ConcurrencyPlugin`, `ConcurrencyRequestHook`, `ConcurrencyResponseHook`

### hyperlane-plugin-cors

Source: `plugin/cors/src/`.

Public initialization:

- `pub fn init(config: CorsConfig) -> &'static Self`

Public root exports:

`CORS_WILDCARD`, `ACCESS_CONTROL_ALLOW_PRIVATE_NETWORK`, `ACCESS_CONTROL_REQUEST_PRIVATE_NETWORK`, `DEFAULT_CORS_MAX_AGE_SECS`, `AllowOrigin`, `CorsConfig`, `CompiledCors`, `CorsPlugin`, `CorsRequestHook`, `CorsResponseHook`, `OriginMatcher`

### hyperlane-plugin-env

Source: `plugin/env/src/`.

Public initialization:

- `pub fn init(plugin: Self) -> &'static Self`

Public root exports:

`DEFAULT_ENV_PREFIX`, `KEY_ADDRESS`, `KEY_HOST`, `KEY_PORT`, `KEY_NODELAY`, `KEY_TTL`, `KEY_PROTOCOL`, `KEY_TLS_CERT`, `KEY_TLS_KEY`, `REDACTED_MARKER`, `EnvError`, `parse_dotenv`, `SecretValue`, `EnvPlugin`

### hyperlane-plugin-etag

Source: `plugin/etag/src/`.

Public initialization:

- `pub fn init(config: EtagConfig) -> &'static Self`
- `pub fn init_with_validator( config: EtagConfig, validator: Arc<dyn EtagValidator>, ) -> &'static Self`

Public root exports:

`DEFAULT_MIN_ETAG_BYTES`, `DEFAULT_PRECONDITION_CONTENT_TYPE`, `DEFAULT_PRECONDITION_BODY`, `EtagStrength`, `hash_entity_bytes`, `compute_etag`, `matches_if_match_strong`, `EtagConfig`, `EtagPlugin`, `EtagRequestHook`, `EtagResponseHook`, `EtagValidator`

### hyperlane-plugin-gateway

Source: `plugin/gateway/src/`.

Public initialization:

- `pub fn init(config: GatewayConfig) -> &'static Self`
- `pub fn init_runtime(runtime: GatewayRuntime) -> &'static Self`

Public root exports:

`DEFAULT_GATEWAY_MAX_BODY_SIZE`, `DEFAULT_CIRCUIT_FAILURE_THRESHOLD`, `DEFAULT_CIRCUIT_RESET_MS`, `DEFAULT_UPSTREAM_TIMEOUT_MS`, `HEADER_X_FORWARDED_FOR`, `HEADER_X_FORWARDED_HOST`, `HEADER_X_FORWARDED_PROTO`, `HEADER_X_GATEWAY_UPSTREAM`, `LoadBalanceStrategy`, `path_matches_prefix`, `build_upstream_url`, `is_hop_by_hop_header`, `RateLimitConfig`, `UpstreamTarget`, `GatewayRoute`, `GatewayConfig`, `GatewayRuntime`, `GatewayPlugin`, `GatewayHook`, `GatewayInterceptor`

### hyperlane-plugin-graphql

Source: `plugin/graphql/src/`.

Public initialization:

- `pub fn init(plugin: Self) -> &'static Self`

Public root exports:

`DEFAULT_GRAPHQL_ENDPOINT`, `DEFAULT_MAX_DEPTH`, `DEFAULT_MAX_FIELDS`, `DEFAULT_MAX_QUERY_BYTES`, `GRAPHQL_JSON_CONTENT_TYPE`, `OperationKind`, `parse_graphql_document`, `FieldSelection`, `ParsedOperation`, `GraphqlFieldArgs`, `GraphqlRequest`, `GraphqlError`, `GraphqlResponse`, `GraphqlConfig`, `FnGraphqlResolver`, `GraphqlPlugin`, `GraphqlHook`, `GraphqlResolver`

`GraphqlFieldArgs` provides `get_arguments`, `get_variables`, `arg`, `arg_str`, and `arg_i64`; `FieldSelection::response_key` resolves aliases. `GraphqlPlugin` provides `new`, `with_query`, `with_mutation`, `init`, `get`, `endpoint`, `execute`, and `handle_http_request`. See [GraphQL](plugin-graphql.md) for usage and HTTP behavior.

### hyperlane-plugin-grpc

Source: `plugin/grpc/src/`.

Public initialization:

- `pub fn init(config: GrpcConfig, router: GrpcRouter) -> &'static Self`

Public root exports:

`GRPC_CONTENT_TYPE`, `GRPC_STATUS_HEADER`, `GRPC_MESSAGE_HEADER`, `GRPC_ENCODING_HEADER`, `GRPC_TIMEOUT_HEADER`, `DEFAULT_GRPC_MAX_MESSAGE_SIZE`, `GRPC_FRAME_HEADER_LEN`, `GrpcStatus`, `parse_grpc_timeout`, `percent_encode_grpc_message`, `is_grpc_content_type`, `GrpcError`, `GrpcFrame`, `GrpcConfig`, `GrpcRouter`, `GrpcPlugin`, `GrpcHook`, `GrpcInterceptor`, `GrpcFuture`, `GrpcHandler`

### hyperlane-plugin-health

Source: `plugin/health/src/`.

Public initialization:

- `pub fn init(config: HealthConfig, registry: HealthRegistry) -> &'static Self`

Public root exports:

`DEFAULT_HEALTH_PATH`, `DEFAULT_LIVE_PATH`, `DEFAULT_READY_PATH`, `DEFAULT_HEALTH_CHECK_TIMEOUT_MS`, `DEFAULT_HEALTH_CACHE_TTL_MS`, `HealthStatus`, `CheckOutcome`, `CheckReport`, `HealthReport`, `HealthConfig`, `HealthRegistry`, `HealthPlugin`, `HealthHook`, `HealthCheck`, `HealthFuture`

### hyperlane-plugin-idempotency

Source: `plugin/idempotency/src/`.

Public initialization:

- `pub fn init(config: IdempotencyConfig) -> &'static Self`
- `pub fn init_with_store( config: IdempotencyConfig, store: Arc<dyn IdempotencyStore>, ) -> &'static Self`

Public root exports:

`DEFAULT_IDEMPOTENCY_KEY_HEADER`, `HEADER_IDEMPOTENT_REPLAYED`, `HEADER_VALUE_REPLAYED_TRUE`, `ATTR_IDEMPOTENCY_GUARD`, `DEFAULT_IDEMPOTENCY_TTL_MS`, `DEFAULT_IN_FLIGHT_TTL_MS`, `DEFAULT_IDEMPOTENCY_MAX_ENTRIES`, `DEFAULT_IDEMPOTENCY_MAX_BYTES`, `DEFAULT_IDEMPOTENCY_MAX_BODY_BYTES`, `DEFAULT_MAX_KEY_LEN`, `IdempotencyLookup`, `compute_request_fingerprint`, `StoredIdempotentResponse`, `IdempotencyConfig`, `InMemoryIdempotencyStore`, `IdempotencyInFlightGuard`, `IdempotencyPlugin`, `IdempotencyRequestHook`, `IdempotencyResponseHook`, `IdempotencyStore`, `IdempotencyFuture`

### hyperlane-plugin-ip-filter

Source: `plugin/ip_filter/src/`.

Public initialization:

- `pub fn init(config: IpFilterConfig) -> &'static Self`

Public root exports:

`ATTR_CLIENT_IP`, `DEFAULT_REJECT_BODY`, `DEFAULT_REJECT_CONTENT_TYPE`, `DEFAULT_MAX_TRUSTED_HOPS`, `IpNet`, `IpFilterAction`, `IpFilterError`, `canonicalize_ip`, `ClientIp`, `IpFilterDecision`, `IpFilterConfig`, `CidrTable`, `CompiledIpFilter`, `IpFilterPlugin`, `IpFilterHook`

### hyperlane-plugin-logger

Source: `plugin/logger/src/`.

Public initialization:

- `pub fn init(config: LoggerConfig) -> Result<(), String>`

Public root exports:

`DEFAULT_LOGGER_CHANNEL_CAPACITY`, `LevelFilter`, `LogFormat`, `LoggerConfig`, `LoggerPlugin`, `RequestLogger`, `ResponseLogger`, `LogSink`

### hyperlane-plugin-maintenance

Source: `plugin/maintenance/src/`.

Public initialization:

- `pub fn init(config: MaintenanceConfig) -> &'static Self`

Public root exports:

`DEFAULT_BYPASS_HEADER`, `DEFAULT_MAINTENANCE_CONTENT_TYPE`, `DEFAULT_RETRY_AFTER_SECS`, `DEFAULT_MAINTENANCE_BODY`, `DEFAULT_READ_ONLY_BODY`, `MaintenanceMode`, `MaintenanceDecision`, `MaintenanceConfig`, `MaintenancePlugin`, `MaintenanceHook`

### hyperlane-plugin-mcp

Source: `plugin/mcp/src/`.

Public initialization:

- `pub fn init(config: McpServerConfig, registry: McpRegistry) -> &'static Self`

Public root exports:

`DEFAULT_MCP_ENDPOINT`, `DEFAULT_MCP_PROTOCOL_VERSION`, `MCP_SESSION_ID_HEADER`, `DEFAULT_MCP_MAX_SESSIONS`, `DEFAULT_MCP_MAX_BODY_SIZE`, `DEFAULT_MCP_SESSION_TTL_MS`, `McpError`, `McpDispatchOutcome`, `McpServerConfig`, `McpTool`, `McpToolResult`, `McpResource`, `McpResourceContent`, `McpPromptArgument`, `McpPrompt`, `McpRegistry`, `McpPlugin`, `McpHook`, `McpToolFuture`, `McpToolHandler`, `McpResourceFuture`, `McpResourceHandler`, `McpPromptFuture`, `McpPromptHandler`

### hyperlane-plugin-metrics

Source: `plugin/metrics/src/`.

Public initialization:

- `pub fn init(config: MetricsConfig) -> &'static Self`
- `pub fn init_with_registry(config: MetricsConfig, registry: MetricsRegistry) -> &'static Self`

Public root exports:

`DEFAULT_METRICS_ENDPOINT`, `DEFAULT_METRICS_NAMESPACE`, `PROMETHEUS_CONTENT_TYPE`, `DEFAULT_LATENCY_BUCKETS`, `Counter`, `Gauge`, `Histogram`, `MetricsConfig`, `MetricsRegistry`, `MetricsPlugin`, `MetricsRequestHook`, `MetricsResponseHook`

### hyperlane-plugin-mq

Source: `plugin/mq/src/`.

Public initialization:

- `pub fn init(config: MqConfig) -> &'static Self`
- `pub fn init_with_broker(config: MqConfig, broker: Arc<dyn MessageBroker>) -> &'static Self`

Public root exports:

`DEFAULT_MQ_MAX_QUEUE_LEN`, `DEFAULT_MQ_VISIBILITY_TIMEOUT_MS`, `DEFAULT_MQ_MAX_RETRIES`, `DEFAULT_MQ_GROUP`, `DEFAULT_MQ_DLQ_SUFFIX`, `MqError`, `MqConfig`, `MqMessage`, `MqDelivery`, `MqStats`, `InMemoryBroker`, `MqPlugin`, `MessageBroker`, `BrokerFuture`

`InMemoryBroker` has inherent async `subscribe_group`, `publish`, `consume`, `ack`, `nack`, and `stats` methods, plus synchronous DLQ helpers. `MqPlugin::get_broker` returns the built-in broker even when a custom backend was installed; use `get_custom_broker` for that backend. See [MQ](plugin-mq.md).

### hyperlane-plugin-multipart

Source: `plugin/multipart/src/`.

Public initialization:

- `pub fn init(config: MultipartConfig) -> &'static Self`

Public root exports:

`ATTR_PARSED_MULTIPART`, `DEFAULT_MAX_TOTAL_BYTES`, `DEFAULT_MAX_PARTS`, `DEFAULT_MAX_FILES`, `DEFAULT_MAX_FILE_BYTES`, `DEFAULT_MAX_FIELD_BYTES`, `MULTIPART_FORM_DATA_PREFIX`, `DEFAULT_ERROR_CONTENT_TYPE`, `DEFAULT_BAD_MULTIPART_BODY`, `DEFAULT_TOO_LARGE_BODY`, `DEFAULT_DISALLOWED_MIME_BODY`, `MultipartError`, `extract_boundary`, `sanitize_filename`, `sniff_magic_mime`, `UploadedFile`, `ParsedMultipart`, `MultipartConfig`, `MultipartPlugin`, `MultipartHook`

### hyperlane-plugin-negotiate

Source: `plugin/negotiate/src/`.

Public initialization:

- `pub fn init(config: CompressConfig) -> Result<(), String>`

Public root exports:

`CompressConfig`, `CompressMiddleware`, `ConditionalMiddleware`, `EntityTag`

### hyperlane-plugin-openapi

Source: `plugin/openapi/src/`.

Public constructors and accessors:

- `pub fn init(config: OpenApiConfig) -> &'static Self`
- `pub fn new(config: OpenApiConfig) -> Self`
- `pub fn get() -> Option<&'static Self>`
- `pub fn get_spec_etag(&self) -> &str`
- `pub fn get_spec_wire(&self) -> &[u8]`
- `pub fn get_docs_wire(&self) -> &[u8]`

Public root exports:

`OPENAPI_VERSION`, `DEFAULT_SPEC_PATH`, `DEFAULT_DOCS_PATH`, `DEFAULT_OPENAPI_CACHE_CONTROL`, `OpenApiInfo`, `OpenApiServer`, `OpenApiParameter`, `OpenApiResponse`, `OpenApiOperation`, `OpenApiSpec`, `OpenApiConfig`, `OpenApiPlugin`, `OpenapiHook`

`OpenApiSpec::from_inventory` / `with_discovered_routes` consume the core `#[openapi]` registrations. `OpenApiConfig::from_spec`, `with_spec_path`, and `with_docs_path` configure serving; `OpenApiOperation` and `OpenApiSpec` provide fluent builders. See [OpenAPI](openapi.md) for the complete public API and example.

### hyperlane-plugin-problem-details

Source: `plugin/problem_details/src/`.

Public initialization:

- `pub fn init(config: ProblemDetailsConfig) -> &'static Self`

Public root exports:

`PROBLEM_JSON_MEDIA_TYPE`, `PROBLEM_JSON_PREFIX`, `ABOUT_BLANK_TYPE`, `default_title_for_status`, `ProblemDetails`, `ProblemDetailsConfig`, `ProblemDetailsPlugin`, `ProblemDetailsHook`

### hyperlane-plugin-rate-limit

Source: `plugin/rate_limit/src/`.

Public initialization:

- `pub fn init(policy: RateLimitPolicy) -> &'static Self`
- `pub fn init_custom( policy: RateLimitPolicy, store: Arc<dyn RateLimitStore>, key_extractor: Arc<dyn KeyExtractor>, ) -> &'static Self`

Public root exports:

`HEADER_RATE_LIMIT_LIMIT`, `HEADER_RATE_LIMIT_REMAINING`, `HEADER_RATE_LIMIT_RESET`, `DEFAULT_RATE_LIMIT_REQUESTS`, `DEFAULT_RATE_LIMIT_WINDOW_MS`, `DEFAULT_RATE_LIMIT_BURST`, `DEFAULT_RATE_LIMIT_MAX_KEYS`, `RateLimitAlgorithm`, `RateLimitDecision`, `RateLimitPolicy`, `ShardedRateLimiter`, `ClientIpKeyExtractor`, `HeaderKeyExtractor`, `PathAndIpKeyExtractor`, `RateLimitPlugin`, `RateLimitHook`, `KeyExtractor`, `RateLimitStore`

### hyperlane-plugin-rewrite

Source: `plugin/rewrite/src/`.

Public initialization:

- `pub fn init(config: RewriteConfig) -> Result<&'static Self, RewriteError>`

Public root exports:

`ATTR_ORIGINAL_PATH`, `RedirectStatus`, `RewriteAction`, `TrailingSlashMode`, `RewriteOutcome`, `RewriteError`, `ExactRewriteRule`, `PrefixRewriteRule`, `RegexRewriteRule`, `RewriteConfig`, `CompiledRewrite`, `RewritePlugin`, `RewriteHook`

### hyperlane-plugin-rpc

Source: `plugin/rpc/src/`.

Public initialization:

- `pub fn init(config: RpcConfig, router: RpcRouter) -> &'static Self`

Public root exports:

`JSONRPC_VERSION`, `DEFAULT_RPC_ENDPOINT`, `DEFAULT_RPC_MAX_BODY_SIZE`, `DEFAULT_RPC_MAX_BATCH_SIZE`, `RPC_PARSE_ERROR`, `RPC_INVALID_REQUEST`, `RPC_METHOD_NOT_FOUND`, `RPC_INVALID_PARAMS`, `RPC_INTERNAL_ERROR`, `RpcId`, `RpcError`, `RpcRequest`, `RpcResponse`, `RpcConfig`, `RpcRouter`, `RpcPlugin`, `RpcHook`, `RpcInterceptor`, `RpcFuture`, `RpcHandler`

### hyperlane-plugin-scheduler

Source: `plugin/scheduler/src/`.

Public initialization: no process-global `init*`; construct and start the helper explicitly.

Public root exports:

`CRON_ALIAS_HOURLY`, `CRON_ALIAS_DAILY`, `CRON_ALIAS_WEEKLY`, `CRON_ALIAS_MONTHLY`, `JobSchedule`, `SchedulerError`, `CronMask`, `JobMetrics`, `JobMetricsSnapshot`, `FnJobHandler`, `Scheduler`, `SchedulerHandle`, `JobHandler`

### hyperlane-plugin-security

Source: `plugin/security/src/`.

Public initialization:

- `pub fn init(config: SecurityConfig) -> &'static Self`
- `pub fn init_with_rules( config: SecurityConfig, rules: Vec<Arc<dyn SecurityRule>>, ) -> &'static Self`

Public root exports:

`DEFAULT_HSTS_VALUE`, `DEFAULT_CSP_STRICT`, `DEFAULT_X_FRAME_OPTIONS`, `DEFAULT_X_CONTENT_TYPE_OPTIONS`, `DEFAULT_REFERRER_POLICY`, `DEFAULT_PERMISSIONS_POLICY`, `DEFAULT_COOP_VALUE`, `DEFAULT_COEP_VALUE`, `DEFAULT_CORP_VALUE`, `DEFAULT_CSRF_COOKIE_NAME`, `DEFAULT_CSRF_HEADER_NAME`, `DEFAULT_MAX_URI_BYTES`, `DEFAULT_SECURITY_MAX_BODY_BYTES`, `SecurityViolation`, `sha256`, `hmac_sha256`, `constant_time_eq`, `issue_csrf_token`, `verify_csrf_token`, `has_path_traversal`, `SecurityHeadersConfig`, `CsrfConfig`, `RequestGuardConfig`, `SecurityConfig`, `SecurityPlugin`, `SecurityRequestHook`, `SecurityResponseHook`, `SecurityRule`

### hyperlane-plugin-session

Source: `plugin/session/src/`.

Public initialization:

- `pub fn init(config: SessionConfig) -> &'static Self`
- `pub fn init_with_store(config: SessionConfig, store: Arc<dyn SessionStore>) -> &'static Self`

Public root exports:

`ATTR_SESSION_HANDLE`, `DEFAULT_SESSION_COOKIE_NAME`, `DEFAULT_SESSION_COOKIE_PATH`, `DEFAULT_SESSION_SAME_SITE`, `DEFAULT_SESSION_TTL_SECS`, `DEFAULT_MAX_SESSIONS`, `generate_session_id`, `sign_session_cookie`, `verify_session_cookie`, `SessionConfig`, `SessionHandle`, `InMemorySessionStore`, `SessionPlugin`, `SessionRequestHook`, `SessionResponseHook`, `SessionStore`, `SessionFuture`

### hyperlane-plugin-shutdown

Source: `plugin/shutdown/src/`.

Public initialization:

- `pub fn init(coordinator: ShutdownCoordinator) -> &'static Self`

Public root exports:

`DEFAULT_SHUTDOWN_DRAIN_TIMEOUT_MS`, `DEFAULT_SHUTDOWN_CALLBACK_TIMEOUT_MS`, `ShutdownConfig`, `ShutdownReport`, `ShutdownCoordinator`, `ShutdownGuard`, `ShutdownPlugin`, `ShutdownCallback`, `ShutdownFuture`

### hyperlane-plugin-sse

Source: `plugin/sse/src/`.

Public initialization:

- `pub fn init(config: SseConfig) -> &'static Self`

Public root exports:

`SSE_CONTENT_TYPE`, `SSE_CACHE_CONTROL`, `SSE_ACCEL_BUFFERING_HEADER`, `SSE_ACCEL_BUFFERING_VALUE`, `DEFAULT_SSE_HEARTBEAT_MS`, `DEFAULT_SSE_RETRY_MS`, `DEFAULT_SSE_REPLAY_CAPACITY`, `DEFAULT_SSE_CHANNEL_CAPACITY`, `DEFAULT_SSE_MAX_TOPICS`, `SseError`, `SseEvent`, `SseConfig`, `SseHub`, `SseSubscription`, `SseStream`, `SsePlugin`

### hyperlane-plugin-static-files

Source: `plugin/static_files/src/`.

Public initialization:

- `pub fn init(config: StaticFilesConfig) -> Result<&'static Self, String>`

Public root exports:

`DEFAULT_STATIC_MOUNT_PREFIX`, `DEFAULT_STATIC_INDEX_FILE`, `DEFAULT_STATIC_CACHE_CONTROL`, `DEFAULT_STATIC_MAX_CACHE_BYTES`, `DEFAULT_STATIC_MAX_FILE_CACHE_BYTES`, `resolve_safe_path`, `mime_for_path`, `if_none_match_matches`, `parse_byte_range`, `StaticFilesConfig`, `StaticFilesRuntime`, `StaticFilesPlugin`, `StaticFilesHook`

### hyperlane-plugin-tenant

Source: `plugin/tenant/src/`.

Public initialization:

- `pub fn init(config: TenantConfig) -> &'static Self`
- `pub fn init_with_resolver( config: TenantConfig, resolver: Arc<dyn TenantResolver>, ) -> &'static Self`

Public root exports:

`ATTR_TENANT_CONTEXT`, `DEFAULT_TENANT_HEADER`, `MAX_TENANT_ID_LEN`, `DEFAULT_TENANT_ERROR_CONTENT_TYPE`, `DEFAULT_MISSING_TENANT_BODY`, `DEFAULT_UNKNOWN_TENANT_BODY`, `DEFAULT_SUSPENDED_TENANT_BODY`, `TenantStatus`, `TenantSource`, `TenantResolution`, `is_valid_tenant_id`, `TenantRecord`, `TenantContext`, `TenantConfig`, `TenantPlugin`, `TenantHook`, `TenantResolver`

### hyperlane-plugin-timeout

Source: `plugin/timeout/src/`.

Public initialization:

- `pub fn init(config: TimeoutConfig) -> &'static Self`

Public root exports:

`ATTR_REQUEST_DEADLINE`, `DEFAULT_TIMEOUT_MS`, `DEFAULT_TIMEOUT_HEADER`, `HEADER_TIMEOUT_REMAINING_MS`, `DEFAULT_TIMEOUT_CONTENT_TYPE`, `DEFAULT_TIMEOUT_BODY`, `TimeoutError`, `parse_timeout_header_ms`, `timeout_future`, `PrefixTimeout`, `RequestDeadline`, `TimeoutConfig`, `TimeoutPlugin`, `TimeoutRequestHook`, `TimeoutResponseHook`

### hyperlane-plugin-tracing

Source: `plugin/tracing/src/`.

Public initialization:

- `pub fn init(config: TracingConfig, exporters: Vec<Arc<dyn SpanExporter>>) -> &'static Self`
- `pub fn init_default() -> &'static Self`

Public root exports:

`HEADER_TRACEPARENT`, `HEADER_TRACESTATE`, `ATTR_TRACE_CONTEXT`, `generate_trace_id`, `generate_span_id`, `parse_traceparent`, `format_traceparent`, `TraceContext`, `SpanRecord`, `TracingConfig`, `TracingPlugin`, `TracingRequestHook`, `TracingResponseHook`, `SpanExporter`

### hyperlane-plugin-webhook

Source: `plugin/webhook/src/`.

Public initialization:

- `pub fn init(config: WebhookConfig) -> &'static Self`

Public root exports:

`ATTR_WEBHOOK_EVENT`, `HEADER_STRIPE_SIGNATURE`, `HEADER_GITHUB_SIGNATURE_256`, `HEADER_GITHUB_DELIVERY`, `HEADER_SHOPIFY_HMAC_SHA256`, `DEFAULT_TOLERANCE_SECS`, `DEFAULT_REPLAY_TTL_SECS`, `DEFAULT_REPLAY_MAX_ENTRIES`, `DEFAULT_MAX_BODY_BYTES`, `DEFAULT_STRIPE_VERSION`, `GITHUB_SHA256_PREFIX`, `WebhookScheme`, `WebhookRejectReason`, `webhook_now_secs`, `sha256`, `hmac_sha256`, `constant_time_eq`, `encode_hex_32`, `decode_hex_32`, `encode_base64_32`, `decode_base64_32`, `Sha256State`, `HmacSha256Key`, `WebhookSecret`, `WebhookEndpoint`, `WebhookConfig`, `WebhookEvent`, `ReplayNonceCache`, `WebhookVerifier`, `WebhookPlugin`, `WebhookHook`

### hyperlane-plugin-websocket

Source: `plugin/websocket/src/`.

Public initialization:

- `pub fn init(websocket: WebSocket) -> &'static Self`
- `pub fn init_default() -> &'static Self`

Public root exports:

`BroadcastType`, `WebSocket`, `WebSocketPlugin`, `WebSocketConfig`, `BroadcastTypeTrait`

`WebSocketPlugin` exposes `init`, `init_default`, `get`, and `get_websocket`. `WebSocket` exposes the sparse-room hub plus legacy `get_broadcast_map` / `get_mut_broadcast_map` / `set_broadcast_map`; `try_send` returns `Result<Option<usize>, SendError<Vec<u8>>>`. See [WebSocket plugin](hyperlane-plugin-websocket.md).

`WebSocketConfig` derives `Data`, but most fields use `#[set(skip)]`; use the consuming hand-written builder methods in `references/hyperlane-plugin-websocket.md` rather than expecting generated setters. Getters exist only for fields whose getter generation is not skipped.

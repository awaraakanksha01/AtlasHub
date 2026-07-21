# Architecture Decisions

## ADR-001: Async PyMongo API

Client construction is centralized so application code does not scatter connection settings or lifecycle management.

## ADR-002: Tenant isolation at repository boundaries

Every read and write includes `tenant_id`, reducing the chance of accidental cross-tenant access.

## ADR-003: Explicit retry classification

Only transient connectivity and primary-election errors are retried. Validation and duplicate-key errors are not blindly retried.

## ADR-004: Application idempotency

Retryable writes do not prevent a client from repeating the same business request. A unique idempotency-key collection addresses that concern.

## ADR-005: Optional AI integration

Vector search and embedding providers are isolated behind protocols so the core package remains testable and vendor-neutral.

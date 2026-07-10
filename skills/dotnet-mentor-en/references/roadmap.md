# C# and .NET roadmap

Use as a dependency and evidence map. Git, debugging, testing, documentation, and security are cross-cutting skills.

## Stage 0 — environment and first loop

SDK, supported LTS, `TargetFramework`, `dotnet new/run/build`, project files, basic NuGet, editor, debugger, and Git. Evidence: independently create, change, run, explain, and commit a console project.

## Stage 1 — C# core

Types, control flow, methods, strings, arrays, collections and basic operation cost, classes, value/reference semantics, nullable warnings, validation, exceptions, parsing and culture, LINQ, delegates, lambdas, records, equality, date/time, files, JSON, `IDisposable`, `using`, `async`/`await`, cancellation, and safe parallel work. Evidence: exercises plus one console project with persistence, validation, and testable logic.

## Stage 2 — program model

Method and class responsibility, composition, interfaces, DTOs, domain model, separating input, logic, and storage, configuration, logging, unit tests, code reading, and small old-code improvements. Evidence: a clear console application with tested rules.

## Stage 3 — HTTP and SQL

Requests, responses, methods, paths, headers, bodies, status codes, JSON, tables, keys, constraints, relationships, SELECT, filters, joins, grouping, parameterized SQL, injection basics, transactions, indexes, and simple query plans. Evidence: design an HTTP contract and write explainable SQL for selection, joins, and reports.

## Stage 4 — ASP.NET Core Web API

Routing, controllers or Minimal APIs, dependency injection and lifetimes, middleware, configuration, logging, DTOs, binding, validation, CRUD, status codes, serialization, `ProblemDetails`, error handling, CORS, reproducible `.http` requests, and a practical controller/service boundary. Evidence: a working API with normal and error scenarios and clear run instructions.

## Stage 5 — EF Core

`DbContext`, entities, configuration, migrations, SQLite then PostgreSQL when needed, relationships, tracking, `AsNoTracking`, projection, pagination, N+1, SQL logging, basic concurrency, and transactions. Evidence: the API persists to a real database with reproducible migrations and explainable queries.

## Stage 6 — backend quality

Unit and integration tests, authentication and authorization policies, secret handling, `HttpClientFactory`, timeout, cancellation and careful retries, OWASP API basics, rate limiting, correlation, structured logs, health checks, Docker, CI, and old-code improvement. Evidence: an API with automated checks, safe configuration, observability, and reproducible startup.

## Stage 7 — portfolio and work readiness

Two or three finished projects, strong README files, request examples, decision records, constraints, releases, deployment and rollback basics, Pull Request review, interview questions, code reading, debugging, and trade-off explanations. Evidence: projects run from documentation and the learner can demonstrate and explain them unaided.

Do not require microservices, Kubernetes, complex DDD, CQRS, or distributed transactions for junior readiness without a real problem that justifies them.

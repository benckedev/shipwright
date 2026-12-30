# Data consistency and migrations

## Discover before modeling

Compare recent migrations, the ORM definition, the versioned schema, seeds and real queries in the module. Identify the source that governs the schema and the command that generates artifacts. Check the engine and version. Do not use production credentials or change the database to discover its format.

Record the observed pattern for tables or collections, case and pluralization, IDs, relationships, cardinality, tenant scope, nullability, defaults, dates, precision, states, deletion, auditing, indexes, constraints and migration sequence. Cite two analogous objects when possible. Preserve legacy names, even when they differ from the API. Use the existing mapping mechanism. Do not edit migrations already applied or shared.

Example: if the database uses `Order.CustomerId`, the API uses `customerId` and the domain uses `Customer`, follow the current mapping. Do not create `customer_id` as a second representation of the same relationship. Do not duplicate tables or enums to work around naming differences.

## Suggested default only for a new relational database without conventions

- Use the domain language and lowercase `snake_case` for SQL identifiers. Prefer plural tables, primary key `id` and relationship `<entity>_id`. Choose one ID strategy per context and keep compatible types in references. Avoid reserved words and identifiers that depend on quotes.
- If the generator does not name constraints, use deterministic names such as `pk_orders`, `fk_orders_customer_id`, `uq_orders_account_id_external_id`, `ck_orders_amount_nonnegative` and `idx_orders_customer_id_created_at`. Check engine limits and collisions from truncation. Name migrations using the tool's mechanism and the intent, such as `add_external_id_to_orders`.
- Express invariants in the database when supported. Choose nullability, uniqueness, checks, deletion rules and defaults deliberately. Use exact monetary values with explicit currency and scale. Distinguish an instant, a calendar date and a local time. For instants, preserve time zone semantics and normalize at the boundary. Add auditing and soft deletion only if the domain requires them.
- For documents and events, preserve partition keys, identifier format, contract version, validation and retention policy. Plan for reading old versions and for behavior on duplicates. Fit the design to the predominant access pattern.

## Integrity, concurrency and cost

1. Write down the invariant and the scenario that could violate it. For an external reference unique per account, use uniqueness on `(account_id, external_id)` when applicable. Also prevent links across accounts with composite keys or an equivalent mechanism. Check the engine's null semantics. Test the same account, different accounts and a race between two writes.
2. Define the transaction boundary, repeat behavior, partial failure and retries. An existence check before the write does not guarantee uniqueness under concurrency. Avoid duplicated external effects after a retry. Parameterize queries and limit privileges.
3. Derive indexes from filters, ordering, joins, selectivity and observed queries. Check equivalent indexes and write cost. Use the estimated plan first. PostgreSQL executes the statement with `EXPLAIN ANALYZE`. Use real execution only in a safe, representative environment. Measure before and after when claiming performance.

## Safe evolution

- For incompatible changes, prefer to expand, migrate and only then remove the old format. Add the new field compatibly, run a restartable backfill in batches, check counts and invariants, switch readers, observe, and remove the legacy in a separate authorized delivery.
- Check size, locks, time, compatibility with the previous application version, backups and the recovery strategy. Do not assume that DDL is transactional or that undoing a migration recovers data. Stop before loss, truncation or a contract break without explicit authorization.
- On a compatible disposable instance, test creation from scratch and an upgrade from an earlier version with synthetic data. Check preexisting data, constraints, duplicates, orphans, rollback or recovery by a new migration, and consistency with the ORM and contracts. Record what could not be rehearsed. Never treat a test on another engine as proof of equivalence.

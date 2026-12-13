# Hosted Supabase verification

Use a fresh, authorized disposable project. Reserve no resources on the
owner's behalf without approval. This verification is pending. The local
Supabase engine evidence covers database catalogs and real Supabase auth
functions. Hosted routing and Supavisor are separate test targets.

1. Generate one private audit login for this test. Grant CONNECT and no
   application-table privileges, object ownership, elevated role membership
   or BYPASSRLS. Use an admin connection only to prepare the fixture.
2. Create a dedicated schema and a table called `transport_fixture` with RLS
   disabled and no grants to the audit login. Use the test project's direct
   admin route to prepare and later remove the schema and login.
3. Confirm the certificate and configure `sslmode=verify-full` using the
   project's trust material. For the poolers, copy the exact endpoint and
   username format from the test project. Inject each DSN via a local secret
   store. Keep it out of shell history, arguments and saved results.
4. With each endpoint's audit DSN in `RAGE_GUARD_DATABASE_URL`, run these
   commands separately.

```sh
python scripts/verify_transport.py direct
python scripts/verify_transport.py session-pooler
python scripts/verify_transport.py transaction-pooler
```

The probe calls the real audit, confirms the expected finding, checks the
reader cannot select application data, and checks read-only state and a
deliberately short statement timeout in a separate transaction. Also repeat
the official-auth fixture from `scripts/verify_supabase.py` on the isolated
engine. For hosted tests, provision an independently authenticated fixture
reader and equivalent policies through the dedicated test owner. Preserve
positive and negative RLS outcomes without claim values, hostnames or DSNs.

Record exit code, server version, application version, TLS mode and endpoint
type. Startup options, connection reuse and prepared statement behavior can
differ across poolers. A failure must stay visible in the compatibility
matrix. Do not remove TLS, least-privilege grants or timeouts to obtain a pass.
Clean up the fixtures and revoke disposable credentials at the end.

The manual GitHub workflow is prepared for a protected
`disposable-supabase-certification` environment on the default branch.
After authorized repository setup, use a required reviewer and bind
`RAGE_GUARD_DIRECT_DSN`, `RAGE_GUARD_SESSION_DSN` and
`RAGE_GUARD_TRANSACTION_DSN` to fixture-only audit logins with verified TLS.
The workflow only runs the transport checks. Use the separate controlled
auth-context fixture and record its evidence too. No hosted workflow has run.

The stricter owner procedure, endpoint validation, SQL fixture and hidden DSN
prompt are described in [owner verification](OWNER-VERIFICATION.md).

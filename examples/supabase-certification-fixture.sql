-- Run only on the new, empty rage-guard-verification Supabase project.
-- If either fixture name already exists, stop and start over in a fresh project.
BEGIN;
CREATE ROLE rg_cert_transport LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
CREATE SCHEMA rage_guard_transport;
CREATE TABLE rage_guard_transport.transport_fixture (id integer);
CREATE TABLE rage_guard_transport.documents (owner_id uuid);
ALTER TABLE rage_guard_transport.documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE rage_guard_transport.documents FORCE ROW LEVEL SECURITY;
REVOKE ALL ON SCHEMA rage_guard_transport FROM PUBLIC, anon, authenticated, rg_cert_transport;
REVOKE ALL ON ALL TABLES IN SCHEMA rage_guard_transport FROM PUBLIC, anon, authenticated, rg_cert_transport;
GRANT CONNECT ON DATABASE postgres TO rg_cert_transport;
GRANT USAGE ON SCHEMA rage_guard_transport TO authenticated;
GRANT SELECT ON rage_guard_transport.documents TO authenticated;
CREATE POLICY owner_only ON rage_guard_transport.documents
  FOR SELECT TO authenticated USING (auth.uid() = owner_id);
INSERT INTO rage_guard_transport.documents VALUES
  ('11111111-1111-4111-8111-111111111111'),
  ('22222222-2222-4222-8222-222222222222');
COMMIT;

-- Exercise the actual Supabase auth.uid() function against synthetic JWT context.
BEGIN;
SET LOCAL ROLE authenticated;
SELECT set_config('request.jwt.claims', '{"sub":"11111111-1111-4111-8111-111111111111","role":"authenticated"}', true);
DO $$
BEGIN
  IF auth.uid() IS DISTINCT FROM '11111111-1111-4111-8111-111111111111'::uuid
     OR (SELECT array_agg(owner_id) FROM rage_guard_transport.documents)
        IS DISTINCT FROM ARRAY['11111111-1111-4111-8111-111111111111'::uuid] THEN
    RAISE EXCEPTION 'Tenant A isolation or authentication context failed';
  END IF;
END $$;
SELECT set_config('request.jwt.claims', '{"sub":"22222222-2222-4222-8222-222222222222","role":"authenticated"}', true);
DO $$
BEGIN
  IF auth.uid() IS DISTINCT FROM '22222222-2222-4222-8222-222222222222'::uuid
     OR (SELECT array_agg(owner_id) FROM rage_guard_transport.documents)
        IS DISTINCT FROM ARRAY['22222222-2222-4222-8222-222222222222'::uuid] THEN
    RAISE EXCEPTION 'Tenant B isolation or authentication context failed';
  END IF;
END $$;
ROLLBACK;

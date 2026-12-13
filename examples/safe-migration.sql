-- Illustrative migration: adapt role and tenant semantics to your application.
CREATE TABLE public.documents (id uuid PRIMARY KEY, owner_id uuid NOT NULL);
ALTER TABLE public.documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.documents FORCE ROW LEVEL SECURITY;
CREATE POLICY owner_access ON public.documents
  USING (owner_id = nullif(current_setting('request.jwt.claim.sub', true), '')::uuid);

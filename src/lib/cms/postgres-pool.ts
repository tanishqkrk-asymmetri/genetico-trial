type PostgresPoolConfig = {
  connectionString: string;
  connectionTimeoutMillis?: number;
  idleTimeoutMillis?: number;
  max?: number;
};

const DIRECT_SUPABASE_HOST_RE = /^db\.[a-z0-9]+\.supabase\.co$/i;
const SUPAVISOR_POOLER_HOST_RE = /(?:^|\.)pooler\.supabase\.com$/i;
const VERCEL_POOL_MAX = 2;
const VERCEL_POOL_TIMEOUT_MS = 5_000;

function isVercelRuntime() {
  return Boolean(process.env.VERCEL || process.env.VERCEL_ENV);
}

function parsePostgresUrl(connectionString: string): URL | null {
  try {
    return new URL(connectionString);
  } catch {
    return null;
  }
}

/**
 * Payload/Drizzle uses prepared statements and one pooled client at startup.
 * On Vercel that means: session pooler (5432), sslmode=no-verify, and pool max >= 2.
 * Transaction pooler (6543) and Node's default SSL verification 500 in production.
 */
export function normalizePostgresConnectionString(connectionString: string): string {
  const url = parsePostgresUrl(connectionString);
  if (!url) return connectionString;

  const isPooler = SUPAVISOR_POOLER_HOST_RE.test(url.hostname);
  if (!isPooler) return connectionString;

  if (isVercelRuntime() && url.port === "6543") {
    url.port = "5432";
  }

  url.searchParams.set("sslmode", "no-verify");
  url.searchParams.delete("pgbouncer");

  return url.toString();
}

export function getPostgresPoolConfig(): PostgresPoolConfig {
  const raw = (process.env.DATABASE_URI || process.env.DATABASE_URL || "").trim();
  const connectionString = raw ? normalizePostgresConnectionString(raw) : "";
  const parsed = connectionString ? parsePostgresUrl(connectionString) : null;
  const host = parsed?.hostname ?? null;

  console.log("[payload.db] pool", {
    nodeEnv: process.env.NODE_ENV,
    vercel: isVercelRuntime(),
    uriSet: Boolean(raw),
    host,
    port: parsed?.port || null,
    sslmode: parsed?.searchParams.get("sslmode") ?? null,
    directSupabaseHost: Boolean(host && DIRECT_SUPABASE_HOST_RE.test(host)),
    poolerHost: Boolean(host && SUPAVISOR_POOLER_HOST_RE.test(host)),
  });

  if (!host && raw) {
    console.warn("[payload.db] DATABASE_URI is set but is not a valid URL");
  }

  if (host && DIRECT_SUPABASE_HOST_RE.test(host) && isVercelRuntime()) {
    console.warn(
      "[payload.db] Direct Supabase host is IPv6-only on Vercel. Use the Supavisor pooler URL (aws-0-<region>.pooler.supabase.com).",
    );
  }

  if (!isVercelRuntime()) {
    return { connectionString };
  }

  return {
    connectionString,
    max: VERCEL_POOL_MAX,
    connectionTimeoutMillis: VERCEL_POOL_TIMEOUT_MS,
    idleTimeoutMillis: VERCEL_POOL_TIMEOUT_MS,
  };
}

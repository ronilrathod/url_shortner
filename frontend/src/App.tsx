import { useMemo, useState } from "react";
import { shortenUrl } from "./api";
import type { ShortenResponse } from "./api";


function formatDate(epochSeconds: number) {
  const d = new Date(epochSeconds * 1000);
  return d.toLocaleString();
}

export default function App() {
  const [longUrl, setLongUrl] = useState("");
  const [ttlDays, setTtlDays] = useState(30);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ShortenResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const canSubmit = useMemo(() => {
    const v = longUrl.trim();
    return v.startsWith("http://") || v.startsWith("https://");
  }, [longUrl]);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setCopied(false);
    setError(null);
    setResult(null);

    if (!canSubmit) {
      setError("Please enter a valid URL starting with http:// or https://");
      return;
    }

    setLoading(true);
    try {
      const r = await shortenUrl(longUrl.trim(), ttlDays);
      setResult(r);
    } catch (err: any) {
      setError(err?.message ?? "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  async function copyToClipboard() {
    if (!result) return;
    await navigator.clipboard.writeText(result.shortUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 1200);
  }

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "24px 16px",
        fontFamily: "system-ui, Arial",
      }}
    >
      <div style={{ width: "100%", maxWidth: 720 }}>
        <h1 style={{ fontSize: 34, marginBottom: 8, textAlign: "center" }}>TinyURL (Serverless)</h1>
        <p style={{ marginTop: 0, opacity: 0.8, textAlign: "center" }}>
          React + Vite (TS) frontend calling API Gateway + Lambda + DynamoDB.
        </p>

        <form
          onSubmit={onSubmit}
          style={{
            display: "grid",
            gap: 12,
            padding: 16,
            border: "1px solid #ddd",
            borderRadius: 12,
            textAlign: "left",
          }}
        >
        <label style={{ display: "grid", gap: 6 }}>
          <span>Long URL</span>
          <input
            value={longUrl}
            onChange={(e) => setLongUrl(e.target.value)}
            placeholder="https://www.youtube.com/watch?v=..."
            style={{ padding: 10, borderRadius: 10, border: "1px solid #ccc" }}
          />
        </label>

        <label style={{ display: "grid", gap: 6, maxWidth: 220 }}>
          <span>TTL (days)</span>
          <input
            type="number"
            min={1}
            max={3650}
            value={ttlDays}
            onChange={(e) => setTtlDays(Number(e.target.value))}
            style={{ padding: 10, borderRadius: 10, border: "1px solid #ccc" }}
          />
        </label>

        <button
          type="submit"
          disabled={!canSubmit || loading}
          style={{
            padding: "10px 14px",
            borderRadius: 10,
            border: "1px solid #000",
            background: loading ? "#eee" : "#000",
            color: loading ? "#000" : "#fff",
            cursor: loading ? "not-allowed" : "pointer",
            width: "fit-content",
          }}
        >
          {loading ? "Shortening..." : "Shorten"}
        </button>

        {error && (
          <div
            style={{
              padding: 12,
              borderRadius: 10,
              background: "#ffecec",
              border: "1px solid #ffb3b3",
              color: "#000",
            }}
          >
            <strong>Error:</strong> {error}
          </div>
        )}

        {result && (
          <div style={{ padding: 12, borderRadius: 10, background: "#f4fff2", border: "1px solid #bdecb6" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
              <a href={result.shortUrl} target="_blank" rel="noreferrer" style={{ fontWeight: 700 }}>
                {result.shortUrl}
              </a>
              <button
                type="button"
                onClick={copyToClipboard}
                style={{ padding: "6px 10px", borderRadius: 10, border: "1px solid #333", cursor: "pointer" }}
              >
                {copied ? "Copied!" : "Copy"}
              </button>
            </div>

            <div style={{ marginTop: 10, opacity: 0.85 }}>
              <div><strong>Code:</strong> {result.code}</div>
              <div><strong>Expires:</strong> {formatDate(result.expiresAt)}</div>
              <div style={{ wordBreak: "break-all" }}><strong>Original:</strong> {result.longUrl}</div>
            </div>
          </div>
        )}
      </form>

      </div>
    </div>
  );
}

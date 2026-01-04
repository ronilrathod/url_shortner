export type ShortenResponse = {
    code: string;
    shortUrl: string;
    longUrl: string;
    expiresAt: number;
  };
  
  const API_BASE = import.meta.env.VITE_API_BASE_URL as string;
  
  export async function shortenUrl(longUrl: string, ttlDays: number): Promise<ShortenResponse> {
    const res = await fetch(`${API_BASE}/api/shorten`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ longUrl, ttlDays }),
    });
  
    const data = await res.json().catch(() => null);
  
    if (!res.ok) {
      throw new Error(data?.error ?? `Request failed (${res.status})`);
    }
  
    return data as ShortenResponse;
  }

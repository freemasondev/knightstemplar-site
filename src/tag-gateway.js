// Google tag gateway run by this Worker (Site Standards A1, 2026-12-10). Cloudflare's zone
// feature adds the tag to the top of every page, which costs about 1-2 seconds on phones, so it
// is switched off for this zone; instead each page loads /ggg/ itself, late (the
// data-gtag-delay script in <head>), and this forwards /ggg/* to Google's first-party endpoint
// as in Google's manual setup guide.
export function isTagGateway(url) {
  return url.pathname === "/ggg" || url.pathname.startsWith("/ggg/");
}

export async function tagGateway(request, url, tagId) {
  const cf = request.cf || {};
  const headers = new Headers(request.headers);
  const country = cf.country || "";
  const region = cf.regionCode || "";
  if (country) headers.set("X-Forwarded-CountryRegion", region ? `${country}-${region}` : country);
  const ip = request.headers.get("CF-Connecting-IP");
  if (ip) headers.set("X-Forwarded-For", ip);
  headers.set("X-Gtg-Implementation", "Snippet");
  const upstream = new URL(url.pathname + url.search, `https://${tagId.toLowerCase()}.fps.goog`);
  const init = { method: request.method, headers, redirect: "manual" };
  if (!["GET", "HEAD"].includes(request.method)) init.body = request.body;
  const res = await fetch(upstream, init);
  const out = new Response(res.body, res);
  out.headers.set("Cache-Control", "no-store");
  return out;
}

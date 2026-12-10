import { isTagGateway, tagGateway } from "./tag-gateway.js";

// Google tag ID this site's pages load late from /ggg/ (see tag-gateway.js).
const GTG_TAG = "GTM-TC8MHH4V";

// Small Worker in front of the static site. It sends www. to the bare domain
// and keeps every other host (workers.dev, branch previews) out of search
// engines. Everything else is served from the static assets.
const LIVE = "knightstemplar.dev";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (isTagGateway(url)) return tagGateway(request, url, GTG_TAG);
    if (url.hostname === "www." + LIVE) {
      url.hostname = LIVE;
      return Response.redirect(url.toString(), 301);
    }
    const live = url.hostname === LIVE;
    if (!live && url.pathname === "/robots.txt") {
      return new Response("User-agent: *\nDisallow: /\n", { headers: { "content-type": "text/plain" } });
    }
    const res = await env.ASSETS.fetch(request);
    if (live) return res;
    const out = new Response(res.body, res);
    out.headers.set("X-Robots-Tag", "noindex, nofollow");
    return out;
  },
};

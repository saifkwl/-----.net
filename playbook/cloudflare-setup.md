# Cloudflare setup — owner steps (kit v2, tested on the first live site)

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


Claude: copy this file to `state/cloudflare-setup.md` with `<domain>` replaced and the §7 page list filled in.

Do these in order. The site is NOT indexable until Claude switches `launch_mode: live` (step 6).

## 1. Add the domain to Cloudflare (skip if it is already there)
1. dash.cloudflare.com → **Add a domain** → type `<domain>` → choose the **Free** plan.
2. Cloudflare shows 2 nameservers (e.g. `xxx.ns.cloudflare.com`). At the company where you bought the domain,
   replace the old nameservers with these two. Wait until Cloudflare says **Active** (minutes to a few hours).
3. Delete any old A/CNAME records for `<domain>` and `www` that point to an old host (keep email (MX/TXT) records if you use email on this domain).

## 2. Create the Pages project
1. **Workers & Pages** → **Create** → **Pages** → **Connect to Git** → choose GitHub repo `saifkwl/<domain>`.
2. Settings:
   - Production branch: `main`
   - Framework preset: `Astro`
   - Build command: `npm run build`
   - Build output directory: `dist`
   - (Node version comes from the `.node-version` file — pin an exact version ≥ the `engines.node` of the installed Astro, e.g. 22.23.5; Astro 7 refuses older Node 22 releases.)
3. **Save and Deploy**. When it finishes you get `https://<project>.pages.dev`. Open it and check the site.
   (pages.dev copies are noindex on purpose, from `public/_headers`.)

## 3. Attach the domain
1. Pages project → **Custom domains** → **Set up a custom domain** → `<domain>` → **Activate domain**.
   Cloudflare adds the DNS record itself.
2. Repeat for `www.<domain>` (so `www` has a proxied DNS record — needed for the redirect).
3. Wait until both show **Active** with SSL.

## 4. www → root 301 redirect
Domain `<domain>` → **Rules** → **Redirect Rules** (or Rules → Overview → Create rule → Redirect Rule) →
use the template **"Redirect from WWW to Root"**, or create it by hand:
- Rule name: `www to root`
- When incoming requests match: **Hostname equals** `www.<domain>`
- Then: **Dynamic** redirect, expression `concat("https://<domain>", http.request.uri.path)`
- Status code: **301**, **Preserve query string**: on
- Deploy.
Test: `https://www.<domain>/<any-page>/` must go to `https://<domain>/<any-page>/` in one step.

## 5. Basic settings (domain <domain>)
| Where | Setting |
|---|---|
| SSL/TLS → Overview | **Full (strict)** |
| SSL/TLS → Edge Certificates | **Always Use HTTPS**: On · **Automatic HTTPS Rewrites**: On · **Minimum TLS**: 1.2 · HSTS: leave off for now (turn on after a few weeks with no problems) |
| Speed / Optimization | **Rocket Loader**: Off (it can break the WhatsApp form script) |
| Caching → Configuration | **Crawler Hints**: On (tells search engines about updates) |
| Pages project → Metrics | **Web Analytics**: Enable (free, no cookie banner needed) |
| Security → Bots | Leave defaults. Do not turn on "Block AI bots" if you want AI search engines to read the site |
| DNS | `<domain>` and `www` records **Proxied** (orange cloud) |

## 6. Tell Claude "launch"
Claude sets `launch_mode: live`, runs QA (0 errors), merges to `main`; Cloudflare redeploys automatically.

## 7. After launch (owner)
1. Google Search Console → Add property → **Domain** → `<domain>` (verify with the DNS TXT record; Cloudflare can add it in one click).
2. Sitemaps → submit `https://<domain>/sitemap-index.xml`.
3. URL Inspection → Request indexing for: home + the top 5 money pages (Claude fills the list).
4. Bing Webmaster Tools → Import from Google Search Console.
5. Indexing takes days to weeks; keep adding batches.

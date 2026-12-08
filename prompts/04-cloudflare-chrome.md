# Prompt for Claude in Chrome — Cloudflare setup for فني-تكييف-الكويت.net

Paste everything below the line into a Claude chat that has the Chrome extension, while you are logged in to Cloudflare.

---

You are helping me set up Cloudflare for my website. I am logged in to dash.cloudflare.com in this Chrome window.
Domain (Arabic): فني-تكييف-الكويت.net — punycode: **xn-----dtdkc7kcpdjp6ardag.net** (Cloudflare shows the punycode form).
GitHub repo: **saifkwl/-----.net**, production branch **main**. The domain is already added to Cloudflare.

Rules: do not delete anything you are not told to delete. Do not touch MX / TXT (email) records. Do not buy or upgrade anything.
Before every Save/Deploy, tell me what you will change. At the end, give me a checklist of what is done and what failed.

1. **DNS check** — open the domain → DNS → Records. Write down all records. If there are old A/AAAA/CNAME records for the root
   (`xn-----dtdkc7kcpdjp6ardag.net`) or `www` pointing to an old host or parking page, tell me and ask before deleting them.

2. **Pages project** (skip if a Pages project for this repo already exists — then check its settings match):
   Workers & Pages → Create → Pages → Connect to Git → repo `saifkwl/-----.net`.
   - Production branch: `main` · Framework preset: `Astro` · Build command: `npm run build` · Build output directory: `dist`
   - Environment variable (Production and Preview): `NODE_VERSION` = `22.23.5` (the repo also has a `.node-version` file with this).
   - Save and Deploy. Wait for the build to succeed and open the `*.pages.dev` URL to check the site loads (Arabic, right-to-left).
   If the build fails, copy the last 40 lines of the build log for me.

3. **Custom domains** — Pages project → Custom domains → Set up a custom domain:
   add `xn-----dtdkc7kcpdjp6ardag.net`, then add `www.xn-----dtdkc7kcpdjp6ardag.net`. Wait until both show **Active** with SSL.
   DNS records for root and www must be **Proxied** (orange cloud).

4. **www → root 301 redirect** — domain → Rules → Redirect Rules → create rule (or use template "Redirect from WWW to Root"):
   - Name: `www to root`
   - When: Hostname equals `www.xn-----dtdkc7kcpdjp6ardag.net`
   - Then: Dynamic redirect, expression `concat("https://xn-----dtdkc7kcpdjp6ardag.net", http.request.uri.path)`
   - Status 301, Preserve query string: ON → Deploy.
   Test: open `https://www.xn-----dtdkc7kcpdjp6ardag.net/services/` → must land on `https://xn-----dtdkc7kcpdjp6ardag.net/services/` in one step.

5. **SSL/TLS** — Overview: **Full (strict)**. Edge Certificates: **Always Use HTTPS** ON, **Automatic HTTPS Rewrites** ON,
   **Minimum TLS Version** 1.2. HSTS: leave OFF for now.

6. **Speed** — Speed/Optimization: **Rocket Loader OFF** (it breaks the WhatsApp form). Leave other speed settings at default.

7. **Caching** — Caching → Configuration: **Crawler Hints ON**. Do not create cache rules.

8. **Security → Bots** — leave defaults. Make sure "Block AI bots / AI Scrapers and Crawlers" is **OFF** (we want AI search to read the site).
   Bot Fight Mode: leave OFF.

9. **Web Analytics** — Pages project → Metrics → enable Web Analytics (free).

10. **Email routing** — do nothing.

11. **Final check** — open these and tell me the result (status / final URL):
    - `http://xn-----dtdkc7kcpdjp6ardag.net/` → must redirect to https
    - `https://xn-----dtdkc7kcpdjp6ardag.net/` → loads
    - `https://www.xn-----dtdkc7kcpdjp6ardag.net/areas/` → 301 to root `/areas/`
    - `https://xn-----dtdkc7kcpdjp6ardag.net/robots.txt` and `/sitemap-index.xml` → load
    Note: while the site is in preview mode every page has `noindex` on purpose. That is expected until I tell Claude Code "launch".

Give me the final checklist (done / failed / skipped, with reason).

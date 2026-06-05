# AI Consulting — Server + Blog + SEO Research

Everything for the AI consulting blog lives in `~/projects/ai-consulting/`. This is the operator's guide.

---

## Directory Layout

```
~/projects/ai-consulting/
├── blog/                          # Astro site source
│   ├── src/
│   │   ├── content/blog/          # ← write new posts here (.md files)
│   │   ├── pages/                 # static pages (index, about, apply)
│   │   ├── layouts/BlogPost.astro # post template with FAQ + CTA
│   │   ├── components/BaseHead.astro  # SEO meta emitter (canonical, OG, JSON-LD)
│   │   └── consts.ts              # ← change SITE_URL here when you get a domain
│   ├── public/                    # static assets (robots.txt lives here)
│   ├── dist/                      # built output (served by Caddy)
│   └── astro.config.mjs
│
├── caddy/
│   ├── Caddyfile                  # web server config (local + production blocks)
│   └── access.log                 # request logs (rotated)
│
├── scripts/
│   ├── dfs_client.py              # DataForSEO API wrapper
│   └── research.py                # CLI: keyword research, volume, YouTube SERP
│
├── research/
│   ├── plans/                     # markdown reports (transferred from local Mac)
│   │   ├── youtube_seo_plan.md
│   │   ├── long_tail_buyer_intent_keywords.md
│   │   └── ai_consultant_services_longtail.md
│   ├── keywords/                  # (empty — drop new keyword JSONs here)
│   ├── raw/                       # (empty — drop raw API responses here)
│   └── reports/                   # (empty — for new analysis output)
│
└── docs/                          # (empty — for additional operator docs)

~/.config/ai-consulting/.env       # DataForSEO credentials (mode 600)
~/.config/systemd/user/caddy.service  # auto-restart Caddy on boot/crash
```

---

## Day-to-Day Operations

### Add a new blog post

```bash
cd ~/projects/ai-consulting/blog
# Create a new markdown file in src/content/blog/
# The frontmatter schema (enforced at build time) requires:
#   title, description, pubDate, primaryKeyword, secondaryKeywords, category
#   (optional: heroImage, faqs, updatedDate, author, draft)
nvim src/content/blog/my-new-post.md
npm run build
systemctl --user reload caddy
```

### Test changes locally before building

```bash
cd ~/projects/ai-consulting/blog
npm run dev   # serves on http://localhost:4321
```

### Rebuild and redeploy

```bash
cd ~/projects/ai-consulting/blog
npm run build
# Caddy serves from dist/ — no restart needed unless you change Caddyfile
```

### Run keyword research

```bash
# Search volume for specific keywords
python3 ~/projects/ai-consulting/scripts/research.py volume "ai consultant services" "ai for small business"

# Get 1000 keyword suggestions for a seed
python3 ~/projects/ai-consulting/scripts/research.py suggest "ai consulting" --out ~/projects/ai-consulting/research/raw/ai-consulting-suggest.json

# YouTube SERP for a keyword (top videos ranking)
python3 ~/projects/ai-consulting/scripts/research.py youtube "claude code tutorial"

# Multi-seed long-tail filter (5+ words, business owner intent)
python3 ~/projects/ai-consulting/scripts/research.py longtail \
  "ai consulting" "ai consultant" "ai for small business" \
  --min-words 5 --min-vol 100 \
  --out ~/projects/ai-consulting/research/keywords/longtail-business.json
```

### Manage Caddy

```bash
systemctl --user status caddy        # check status
systemctl --user reload caddy        # reload Caddyfile (no downtime)
systemctl --user restart caddy       # full restart
tail -f ~/projects/ai-consulting/caddy/access.log | jq  # live access log
```

---

## Going to Production (Point Your Domain at Spark)

1. **Set DNS:** point your domain's A record (and `www` if you want it) at this server's public IP
2. **Update `consts.ts`:**
   ```bash
   sed -i 's|https://ai-consulting.example.com|https://yourdomain.com|g' \
     ~/projects/ai-consulting/blog/src/consts.ts
   sed -i 's|ai-consulting.example.com|yourdomain.com|g' \
     ~/projects/ai-consulting/blog/public/robots.txt
   ```
3. **Update `Caddyfile`:** uncomment the production block and replace `yourdomain.com` with your real domain. Caddy will auto-provision Let's Encrypt SSL.
4. **Bind to ports 80/443** (requires one-time root setup):
   ```bash
   sudo setcap 'cap_net_bind_service=+ep' ~/.local/bin/caddy
   sudo loginctl enable-linger $USER   # so user service runs without login
   ```
5. **Rebuild + reload:**
   ```bash
   cd ~/projects/ai-consulting/blog && npm run build
   systemctl --user reload caddy
   ```
6. **Verify in browser:** load `https://yourdomain.com`, then check meta tags with view-source, then submit `https://yourdomain.com/sitemap-index.xml` to Google Search Console.

---

## SEO Surface (What This Blog Already Does Right)

Every page emits:
- ✅ Canonical URL
- ✅ Full Open Graph tags (og:type, og:title, og:description, og:image, og:locale, article:*)
- ✅ Twitter Card (summary_large_image)
- ✅ JSON-LD Article schema with Publisher/Organization
- ✅ JSON-LD FAQPage schema (when frontmatter has `faqs:` — eligible for rich results)
- ✅ Sitemap auto-generated (`/sitemap-index.xml` + `/sitemap-0.xml`)
- ✅ RSS feed (`/rss.xml`)
- ✅ robots.txt with explicit allowances for GPTBot, ClaudeBot, PerplexityBot
- ✅ Aggressive caching headers for static assets (1-year immutable)
- ✅ Security headers (HSTS-ready, X-Frame-Options, X-Content-Type-Options, Permissions-Policy)
- ✅ Title length validation at build time (≤70 chars)
- ✅ Meta description length validation at build time (120-160 chars)
- ✅ Breadcrumb nav on every post
- ✅ Internal linking between pillar posts

---

## Existing Pillar Posts (Targets and Volume)

| Slug | Primary keyword | Vol/mo | Secondary keywords combined |
|---|---|---|---|
| `/blog/ai-consultant-for-small-business` | `ai consultant for small business` | 480 | +1,260/mo |
| `/blog/ai-consulting-services` | `ai consultant services` | 2,900 | +5,800/mo |
| `/blog/best-ai-tools-for-business` | `best ai tools for business` | 1,600 | +4,720/mo |

Combined addressable monthly demand: **~12,000+ searches/mo** across the three pillar pages.

---

## Adding More Posts (Ranked Backlog)

Pulled from `research/plans/long_tail_buyer_intent_keywords.md`. Make in this order for max ROI:

1. AI receptionist for small business (880/mo, $59 CPC) — `ai-receptionist-for-small-business`
2. AI software for small business (590, $53) — `ai-software-for-small-business`
3. AI assistant for small business (590, $21) — `ai-assistant-for-small-business`
4. AI consultant for small business pricing — pricing-focused companion to pillar 1
5. AI tools for accountants (480, $30) — vertical
6. AI tools for lawyers (260, $29) — vertical
7. AI bookkeeping for small business (140, $56) — vertical
8. AI for real estate agents (260) — vertical
9. AI automation for small business (210, $30) — broad
10. AI marketing tools for small business (260, $34) — vertical

---

## DataForSEO Cost Budgeting

The research scripts cost roughly:
- Search volume: ~$0.075 per call (up to 1000 kw per call)
- Keyword suggestions: ~$0.0115 per call (up to 1000 results)
- YouTube SERP: ~$0.002 per call (one keyword)

A full vertical research pass (8 seeds, 1000 suggestions each, ~30 follow-up volume lookups) costs about **$0.50**.

Account: `mikee@mikee.ai`. Credentials in `~/.config/ai-consulting/.env`.

---

## Things Intentionally Left Undone

These are deliberate — flag for next session if you want them built:

- **No `/apply` form backend.** The `/apply` page has a placeholder div. Drop in Typeform, Calendly, or your CRM intake embed.
- **No OG image.** `public/og-default.png` doesn't exist yet — when you load a page in a social preview, the image will be a broken link. Generate a branded one (1200×630) and drop it in `public/`.
- **No favicon.svg.** Same — drop one in `public/` to replace the Astro default.
- **No Google Search Console / Analytics.** Add GSC verification meta tag to `BaseHead.astro` after you verify the site in GSC.
- **No CI/CD.** Currently rebuilds happen via SSH. Hook up a Git remote and a deploy script if/when you want automated builds.
- **No content for verticals.** Backlog above lists 10 more posts to write.

---

## Troubleshooting

**Caddy won't start:**
```bash
~/.local/bin/caddy validate --config ~/projects/ai-consulting/caddy/Caddyfile --adapter caddyfile
journalctl --user -u caddy -n 50
```

**Astro build fails on content schema:** check the post's frontmatter — every required field in `src/content.config.ts` must be present.

**DataForSEO returns 401:** credentials in `~/.config/ai-consulting/.env` may be wrong. Test:
```bash
python3 ~/projects/ai-consulting/scripts/dfs_client.py test
```

**Node/npm not on PATH after fresh login:** ensure `.bashrc` sources fnm (already added during setup):
```bash
grep "fnm env" ~/.bashrc
```

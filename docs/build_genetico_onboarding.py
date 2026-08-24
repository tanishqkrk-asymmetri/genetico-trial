from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "GENETICO-ONBOARDING-ARCHITECTURE.docx"

BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "0B2545"
MUTED = "5F6B7A"
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"
CALLOUT = "F4F6F9"
WHITE = "FFFFFF"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths_dxa):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(widths_dxa[idx]))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_font(run, name="Calibri", size=11, color=None, bold=False, italic=False):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_text(p, text, **kwargs):
    r = p.add_run(text)
    set_font(r, **kwargs)
    return r


def set_spacing(p, before=0, after=6, line=1.25, keep=False):
    fmt = p.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line
    if keep:
        fmt.keep_with_next = True


def add_para(doc, text="", style="Normal", before=0, after=6, line=1.25, color=None, bold=False, italic=False):
    p = doc.add_paragraph(style=style)
    set_spacing(p, before, after, line)
    if text:
        add_text(p, text, color=color, bold=bold, italic=italic)
    return p


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.375 + level * 0.25)
    p.paragraph_format.first_line_indent = Inches(-0.188)
    set_spacing(p, after=4, line=1.25)
    add_text(p, text)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.left_indent = Inches(0.375)
    p.paragraph_format.first_line_indent = Inches(-0.188)
    set_spacing(p, after=4, line=1.25)
    add_text(p, text)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.add_run(text)
    return p


def add_callout(doc, label, text, fill=CALLOUT):
    table = doc.add_table(rows=1, cols=1)
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    set_spacing(p, after=0, line=1.2)
    add_text(p, f"{label}: ", color=INK, bold=True)
    add_text(p, text, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_table(doc, headers, rows, widths, font_size=9.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_shading(cell, LIGHT_BLUE)
        p = cell.paragraphs[0]
        set_spacing(p, after=0, line=1.1, keep=True)
        add_text(p, h, size=font_size, color=INK, bold=True)
    set_repeat_table_header(table.rows[0])
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            set_spacing(p, after=0, line=1.1)
            add_text(p, str(value), size=font_size, color=INK)
    set_table_geometry(table, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)
    return table


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.15)
    p.paragraph_format.right_indent = Inches(0.15)
    set_spacing(p, after=8, line=1.05)
    for i, line in enumerate(text.splitlines()):
        add_text(p, line, name="Consolas", size=9.2, color=INK)
        if i < len(text.splitlines()) - 1:
            add_text(p, "\n", name="Consolas", size=9.2, color=INK)
    p._p.get_or_add_pPr().append(OxmlElement("w:shd"))
    p._p.pPr[-1].set(qn("w:fill"), "F7F8FA")
    return p


def configure(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    for level, size, color, before, after in [(1, 16, BLUE, 18, 10), (2, 13, BLUE, 14, 7), (3, 12, DARK_BLUE, 10, 5)]:
        style = styles[f"Heading {level}"]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    if "Caption" not in styles:
        styles.add_style("Caption", WD_STYLE_TYPE.PARAGRAPH)
    styles["Caption"].font.name = "Calibri"
    styles["Caption"].font.size = Pt(9)
    styles["Caption"].font.italic = True
    styles["Caption"].font.color.rgb = RGBColor.from_string(MUTED)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_spacing(header, after=0, line=1)
    add_text(header, "GENETICO  /  ENGINEERING ONBOARDING", size=8.5, color=MUTED, bold=True)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_spacing(footer, after=0, line=1)
    add_text(footer, "Internal reference  |  Repository state reviewed 12 Aug 2026", size=8.5, color=MUTED)


def build():
    doc = Document()
    configure(doc)

    # Cover / masthead
    p = doc.add_paragraph()
    set_spacing(p, before=20, after=8, line=1)
    add_text(p, "ENGINEERING ONBOARDING GUIDE", size=10, color=BLUE, bold=True)
    p = doc.add_paragraph()
    set_spacing(p, after=6, line=1.0)
    add_text(p, "Genetico", size=31, color=INK, bold=True)
    p = doc.add_paragraph()
    set_spacing(p, after=18, line=1.15)
    add_text(p, "Codebase map, architecture, data flow, and developer workflow", size=15, color=MUTED)
    add_callout(doc, "Read this first", "Genetico is a Next.js 16 App Router site paired with Payload CMS 3. Public pages read through a small CMS adapter that deliberately falls back to checked-in defaults when the database is unavailable or empty. Payload edits trigger Next.js path revalidation so the CMS remains the source of truth without making local development depend on a live database.")
    add_table(doc, ["At a glance", "Repository evidence"], [
        ("Runtime", "Node >= 20.11; .nvmrc pins 22; React 19; Next 16.2.6"),
        ("CMS / data", "Payload 3.85.x; PostgreSQL adapter; optional Supabase S3 storage"),
        ("Primary routes", "/, /about-us, /platform, /hospital, /life-science, /public-health, /resources, /blog"),
        ("Admin / APIs", "/admin; Payload REST under /api/*; contact handler at /api/contact"),
        ("Quality gates", "eslint, typecheck, Prettier, production build; Husky + lint-staged on commit"),
    ], [2500, 6860], font_size=9.6)
    add_para(doc, "Purpose", style="Heading 2")
    add_para(doc, "This guide is an evidence-based orientation for engineers, designers, content operators, and reviewers joining the repository. It explains where to look before changing a page, how content travels from Payload to rendered UI, how cache invalidation works, and which commands define a safe change workflow.")
    add_para(doc, "Scope note: this is a repository map, not a product specification. Where the code and existing docs disagree, the code and current configuration are treated as authoritative and the discrepancy is called out.", color=MUTED, italic=True)

    add_heading(doc, "1. Mental model", 1)
    add_para(doc, "Think of the application as three cooperating surfaces:")
    add_table(doc, ["Surface", "Responsibility", "Primary locations"], [
        ("Public site", "Server-rendered marketing, solution, resource, blog, legal, and utility pages; shared navigation/footer/chrome.", "src/app/(site), src/components, src/lib/seo.ts"),
        ("Content system", "Payload collections/globals, admin UI, media, REST API, seed data, and revalidation hooks.", "src/payload.config.ts, src/payload, src/app/(payload)"),
        ("Integration edge", "Contact-form email delivery, media redirects, SEO metadata, sitemap/robots, analytics bootstrap.", "src/app/api/contact, src/middleware.ts, src/lib/contact.ts, src/app/sitemap.ts"),
    ], [1800, 4100, 3460])
    add_callout(doc, "Boundary to preserve", "Page components should compose UI from page-data functions and typed view models. They should not grow direct Payload queries, environment-variable branching, or media URL rules. Those concerns already have homes in src/lib/cms and src/lib/seo.")

    add_heading(doc, "2. Repository map", 1)
    add_table(doc, ["Path", "What belongs there", "Change when..."], [
        ("src/app", "Next.js route tree, layouts, pages, route handlers, sitemap, robots, favicon.", "Adding/changing a URL, page-level metadata, or an HTTP endpoint."),
        ("src/app/(site)", "Public site route group and shared site layout.", "Changing a marketing page or site-wide chrome."),
        ("src/app/(payload)", "Payload admin layout, catch-all admin route, generated REST route, custom SCSS/import map.", "Changing CMS admin behavior; generated route files should remain generated."),
        ("src/components/landing", "Page-section UI for home, platform, solutions, resources, public health, and about pages.", "Changing presentation/layout of a page section."),
        ("src/components/motion", "Reveal, parallax, scroll progress, Safari fixes, and motion wrappers.", "Changing scroll-linked behavior or animation primitives."),
        ("src/lib/cms", "Payload client lifecycle, queries, page-data mapping, defaults, typed CMS helpers, media resolution, revalidation.", "Changing the content contract or fallback behavior."),
        ("src/payload/collections", "Repeatable content schemas such as BlogPosts, TeamMembers, Partners, SolutionPages, Media, and resources.", "Adding a record type or changing fields/editing behavior."),
        ("src/payload/globals", "Single-record page/site settings and section schemas.", "Changing copy/section fields that are edited once per page or site."),
        ("src/payload/admin", "Grouped navigation, custom nav, dashboard cards, field widgets, and admin-only styles.", "Changing editor ergonomics or admin grouping."),
        ("src/payload/seed", "Idempotent seed and cleanup scripts for migrating hardcoded/default content into CMS.", "Initializing a database or reconciling legacy page globals."),
        ("public", "Static images, SVGs, fonts, logos, and other browser-served assets.", "Adding an asset that does not belong in CMS media."),
        ("next.config.ts", "Payload wrapper, Supabase image host, security header, redirects.", "Changing framework/runtime integration or media delivery."),
    ], [1900, 4100, 3360], font_size=9.1)

    add_heading(doc, "3. Route and rendering map", 1)
    add_para(doc, "The App Router uses route groups to separate public-site and Payload concerns without adding those group names to URLs. The root layout loads fonts, Google Tag Manager, global CSS, and application metadata. The site layout then loads navigation, footer, site settings, JSON-LD, and the shared AppChrome around each public page.")
    add_table(doc, ["URL", "Entry point", "Data / rendering notes"], [
        ("/", "src/app/(site)/page.tsx", "getHomePageData(); animated/parallax landing composition."),
        ("/about-us", "about-us/page.tsx", "getAboutPageData(); team and grants collections plus page globals."),
        ("/platform", "platform/page.tsx", "getPlatformPageData(); feature/infrastructure/security globals."),
        ("/hospital", "hospital/page.tsx", "Solution variant hospital; shared solutions-page components."),
        ("/life-science", "life-science/page.tsx", "Solution variant pharma; CMS slug is pharma."),
        ("/public-health", "public-health/page.tsx", "getPublicHealthPageData(); public-health globals."),
        ("/resources", "resources/page.tsx", "getResourcesPageData(); videos, deep dives, articles, and blog posts."),
        ("/blog", "blog/page.tsx", "Lists getBlogPosts() and uses resource-page listing metadata."),
        ("/blog/[slug]", "blog/[slug]/page.tsx", "generateStaticParams() from getAllBlogSlugs(); notFound() when missing."),
        ("/privacy-policy", "privacy-policy/page.tsx", "Legal content with CMS/default behavior."),
        ("/admin", "(payload)/admin/[[...segments]]", "Payload RootPage + generated import map; custom navigation/widgets."),
        ("/api/contact", "src/app/api/contact/route.ts", "Validates JSON and sends email through Resend."),
        ("/api/*", "(payload)/api/[...slug]/route.ts", "Generated Payload REST handlers for GET/POST/PATCH/PUT/DELETE/OPTIONS."),
    ], [1800, 2900, 4660], font_size=9.0)
    add_para(doc, "Caching signal", style="Heading 2")
    add_para(doc, "The root layout and most public pages export revalidate = 60. Blog detail pages also generate static params from the CMS adapter. Treat this as a one-minute freshness baseline, not as the only freshness mechanism: Payload hooks call revalidatePath immediately after content edits.")

    add_heading(doc, "4. Content and data flow", 1)
    add_para(doc, "The key design choice is the CMS adapter. Page components call functions such as getHomePageData() or getResourcesPageData(). Those functions fan out to typed global/collection helpers, map CMS records into UI-friendly view models, resolve media URLs, and merge partial CMS content with defaults.")
    add_code(doc, "Browser request\n  -> Next.js route page\n  -> src/lib/cms/page-data.ts\n  -> src/lib/cms/queries.ts\n  -> cached Payload client\n  -> PostgreSQL / optional S3 media\n  -> typed mapper + fallback defaults\n  -> landing components\n  -> HTML / client motion islands")
    add_table(doc, ["Stage", "Implementation", "Important behavior"], [
        ("Client acquisition", "getPayloadClient()", "Lazily initializes and caches a Payload client. Returns null when no database env is configured."),
        ("Availability check", "isCmsConfigured()", "Accepts DATABASE_URI or DATABASE_URL; callers short-circuit to defaults when absent."),
        ("CMS queries", "getGlobal(), getCollection(), getBlogPosts(), getBlogBySlug()", "All catch query failures and return caller-provided fallback data."),
        ("Page shaping", "page-data.ts", "Maps Payload types into page-specific view models and merges partial records with defaults."),
        ("Media", "resolve-media-url.ts + storage-url.ts", "Accepts Payload media objects or legacy URL fields; optional Supabase S3 redirects are supported."),
        ("Presentation", "landing components", "Receives stable props and renders section-specific UI; motion wrappers isolate client behavior."),
    ], [1700, 2800, 4860], font_size=9.2)
    add_callout(doc, "Fallback semantics", "A CMS record is not always all-or-nothing. Many mappers use field-level fallbacks, while collection helpers use a whole-collection fallback when no documents are returned. When debugging a page, verify both the CMS record and its default file under src/lib/cms/defaults.")

    add_heading(doc, "5. Payload model", 1)
    add_para(doc, "Payload is configured centrally in src/payload.config.ts. PostgreSQL is the database adapter, Lexical is the rich-text editor, Sharp supports image processing, and S3 storage is enabled only when all four S3 variables are present. Generated payload-types.ts is the type contract consumed by CMS helpers.")
    add_table(doc, ["Admin group", "Representative globals", "Representative collections"], [
        ("Site-wide", "SiteSettings, Navigation, Footer", "—"),
        ("Home Page", "HomeHero, HomeWhoWeAre, HomeEcosystemChallenges, HomeEcosystemGaps, HomePartners, HomeSecurity, HomeNews, HomeFaqs, HomeCta", "Partners, EcosystemModules, EcosystemGaps"),
        ("About Page", "AboutHero, AboutVision, AboutFoundations, AboutLeadership, AboutGrants, AboutCta", "TeamMembers, GrantsAwards"),
        ("Platform Page", "PlatformHero, PlatformFeatures, PlatformClinicalIntelligence, PlatformLongitudinalCare, PlatformInfrastructure, PlatformSecurity, PlatformCta", "—"),
        ("Solutions Page", "PublicHealthHero, PublicHealthImpact, PublicHealthThreeTier, PublicHealthArchitecture, PublicHealthCta", "SolutionPages"),
        ("Resources", "ResourcesHero, ResourcesFilterTabs, ResourcesBlogsSection, ResourcesBlogListing, ResourcesDeepDivesSection, ResourcesNewsletter", "BlogPosts, FeaturedVideos, ShortVideos, DeepDives, ExternalArticles"),
        ("Legal & Utility", "UtilityPages", "LegalPages"),
        ("Media / System", "—", "Media, Users"),
    ], [1700, 4450, 3210], font_size=8.8)
    add_para(doc, "Admin grouping and cache behavior are coupled through withAdminGroup(). Non-system globals receive an afterChange hook; non-system collections receive afterChange and afterDelete hooks. This makes content editors' save/delete actions part of the public-site freshness path.")

    add_heading(doc, "6. Cache invalidation and freshness", 1)
    add_code(doc, "Payload edit\n  -> withAdminGroup hook\n  -> revalidateAfterGlobalChange / CollectionChange / Delete\n  -> revalidatePublicSite(extraPaths)\n  -> revalidatePath('/', 'layout') + known public pages\n  -> optional record-specific path\n       blog-posts      => /blog/<slug>\n       legal-pages     => /<slug>\n       solution-pages  => /hospital or /life-science")
    add_para(doc, "The hook implementation deliberately catches errors so seed/CLI execution does not fail outside the Next.js runtime. The known public page list currently includes the home, about, platform, hospital, life-science, public-health, resources, blog, coming-soon, and privacy-policy routes. Global prefixes add targeted paths for home-, about-, platform-, public-health-, resources-, and utility-pages globals.")
    add_bullet(doc, "If a newly added CMS-backed route is not in PUBLIC_PAGE_PATHS, add its path and its collection/global mapping before shipping.")
    add_bullet(doc, "If an edit changes a detail URL, add a record-specific path in pathsForCollection().")
    add_bullet(doc, "If a page uses a new global prefix, extend the prefix mapping in the global hook.")

    add_heading(doc, "7. Environment and integrations", 1)
    add_table(doc, ["Variable", "Required?", "Used for"], [
        ("PAYLOAD_SECRET", "Yes for real use", "Payload auth/signing; config has a development fallback that should not be used in production."),
        ("DATABASE_URI or DATABASE_URL", "Yes for CMS", "PostgreSQL connection; development enables Payload db push."),
        ("S3_BUCKET, S3_ACCESS_KEY_ID, S3_SECRET_ACCESS_KEY, S3_ENDPOINT", "Optional as a complete set", "Supabase S3-compatible media storage and public media URLs."),
        ("S3_REGION / S3_PUBLIC_URL", "Optional", "Storage region and explicit public URL override."),
        ("RESEND_API_KEY", "Required for contact email", "Resend client; missing key returns HTTP 503."),
        ("RESEND_FROM / RESEND_TO / RESEND_CC", "Defaults exist", "Contact email sender, recipient, and optional CC."),
        ("NEXT_PUBLIC_SITE_URL / SITE_URL", "Recommended", "Canonical SEO URL; Vercel production URL is a final fallback."),
    ], [2700, 1700, 4960], font_size=9.2)
    add_callout(doc, "Local safety", "Copy .env.example to .env.local and fill only the services you need. Never commit .env, .env.local, database passwords, Payload secrets, S3 credentials, or Resend keys. The repository already ignores environment files, but review `git status` before committing.", fill="FFF8E8")

    add_heading(doc, "8. Developer workflow", 1)
    add_para(doc, "The existing CONTRIBUTING.md defines the intended workflow. The shortest reliable path for a new engineer is:")
    for step in [
        "Use Node 22 (the .nvmrc pin) and install with npm so package-lock.json remains authoritative.",
        "Copy .env.example to .env.local. For UI-only work, the fallback layer can render without a database; for CMS/admin work, configure PostgreSQL and Payload_SECRET.",
        "Start the app with npm run dev and verify both the public site at http://localhost:3000 and the admin at /admin.",
        "For CMS initialization, create an admin user at /admin, then run npm run seed to upsert the known default content.",
        "Make the smallest change in the layer that owns the concern: route/page, page-data mapper, query/default, schema, or component.",
        "Run npm run lint, npm run typecheck, npm run format:check, and npm run build before opening a PR.",
        "Use a conventional commit on a feature/fix/docs branch; Husky runs lint-staged on staged files and commitlint checks the message.",
    ]:
        add_number(doc, step)
    add_code(doc, "nvm use\nnpm install\nCopy-Item .env.example .env.local\nnpm run dev\n\n# quality gates\nnpm run lint\nnpm run typecheck\nnpm run format:check\nnpm run build")
    add_para(doc, "Build note", style="Heading 2")
    add_para(doc, "The build script runs payload generate:importmap before next build. If Payload admin components or field widgets move, regenerate the import map with npm run generate:importmap. If collection/global fields change, regenerate types with npm run generate:types and review the generated diff.")

    add_heading(doc, "9. Change recipes", 1)
    add_table(doc, ["Task", "Start here", "Then verify"], [
        ("Change copy or a page section", "Relevant global schema under src/payload/globals/sections; page-data mapper; default file.", "Admin save, public route, fallback behavior, revalidation hook."),
        ("Add a repeatable content type", "New collection under src/payload/collections; add to payload.config.ts; add typed query/mapper.", "Generate types/import map, seed if needed, admin group, route usage, cache mapping."),
        ("Change page composition", "src/app/(site)/<route>/page.tsx and src/components/landing.", "Server/client boundary, metadata, responsive layout, motion behavior."),
        ("Add blog content", "BlogPosts collection, seed data if migrating defaults, queries.ts, blog detail route.", "Slug uniqueness, generateStaticParams, metadata, missing-post notFound path."),
        ("Change media delivery", "storage-url.ts, resolve-media-url.ts, next.config.ts, middleware.ts.", "Local fallback URL, Supabase public URL, next/image hostname, /api/media/file redirect."),
        ("Change contact form", "get-in-touch.tsx, contact-form.ts, src/app/api/contact/route.ts.", "Required field validation, 503/400/502 responses, Resend configuration, reply-to behavior."),
        ("Change SEO", "src/lib/seo.ts, src/lib/seo-pages.ts, page generateMetadata functions, sitemap.ts/robots.ts.", "Canonical URLs, descriptions, JSON-LD, blog article metadata."),
        ("Change admin navigation", "src/payload/admin/Nav, nav-order.ts, sort-nav-groups.ts, admin-groups.ts.", "Generated import map, permissions, grouped ordering, custom dashboard widgets."),
    ], [2600, 4100, 2660], font_size=8.9)

    add_heading(doc, "10. Debugging guide", 1)
    add_table(doc, ["Symptom", "Likely cause", "Checks"], [
        ("Page shows default content", "CMS not configured, query returned no docs, or query failed and was caught.", "Check DATABASE_URI/DATABASE_URL, Payload admin record, server logs, and the matching default file."),
        ("CMS edit saved but page is stale", "Missing route/global prefix mapping or revalidation ran outside Next runtime.", "Inspect revalidate-site.ts; verify the route is in PUBLIC_PAGE_PATHS and hook wrapper applies to the schema."),
        ("Images fail in production", "S3 variables incomplete, public URL mismatch, or hostname absent from next.config.ts.", "Trace resolveMediaUrl -> storage-url; inspect generated URL and remotePatterns."),
        ("/api/contact returns 503", "RESEND_API_KEY missing.", "Set key in .env.local; retry with valid required fields."),
        ("Admin widget/component missing", "Payload import map is stale.", "Run npm run generate:importmap and restart dev server."),
        ("Types disagree with schema", "payload-types.ts is stale after schema edits.", "Run npm run generate:types; review generated types and mapper assumptions."),
        ("Production build fails after route/schema change", "Generated artifacts, TypeScript, or server/client boundary issue.", "Run typecheck first, then import map generation, then npm run build."),
    ], [2200, 3500, 3660], font_size=9.0)

    add_heading(doc, "11. Architectural strengths and watch-outs", 1)
    add_para(doc, "Strengths to preserve", style="Heading 2")
    for item in [
        "A narrow CMS adapter keeps page components readable and gives the site a resilient no-database mode.",
        "Typed Payload output and page-specific view models reduce schema details leaking into presentation code.",
        "Centralized media resolution supports both CMS media objects and legacy URL fields during migration.",
        "CMS hooks connect editor actions to Next.js cache invalidation, reducing manual publish steps.",
        "The route tree is easy to scan: public pages, Payload admin/API, and integration endpoints are clearly separated.",
    ]:
        add_bullet(doc, item)
    add_para(doc, "Watch-outs", style="Heading 2")
    for item in [
        "Some generated files explicitly warn against manual edits: the Payload REST route, Payload layout, and import map can be overwritten.",
        "The configuration uses a development fallback secret; deployment configuration must provide a real PAYLOAD_SECRET.",
        "The revalidation list is intentionally static. New CMS-backed routes require explicit cache coverage.",
        "The codebase contains both checked-in default content and CMS data. A content change may need updates to schema, mapper, default, and seed depending on the intended behavior.",
        "The blog solution variant is named `pharma` in the CMS while the public route is `/life-science`; keep this mapping explicit.",
        "There are console logs in Payload layout/storage code that may be useful during development but should be reviewed before production hardening.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "12. First-day checklist", 1)
    for item in [
        "Read package.json, CONTRIBUTING.md, CMS.md, AGENTS.md, and this guide.",
        "Run the app without a database and confirm fallback content renders.",
        "If you have database access, create an admin user and inspect the grouped Payload dashboard.",
        "Trace one page end-to-end: `/` -> getHomePageData -> queries -> defaults -> Hero/section components.",
        "Edit one CMS global and confirm the corresponding public page updates after save.",
        "Create or update a blog post and confirm `/blog`, `/blog/[slug]`, metadata, and cache invalidation.",
        "Run all four quality gates and inspect the production build output before your first PR.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "Appendix A. Evidence index", 1)
    add_table(doc, ["Topic", "Primary evidence"], [
        ("Dependency/runtime versions", "package.json, .nvmrc"),
        ("Local setup and branch/commit policy", "CONTRIBUTING.md"),
        ("CMS setup and editor model", "CMS.md, src/payload.config.ts"),
        ("Next route conventions", "src/app/**; installed Next docs under node_modules/next/dist/docs/01-app/"),
        ("CMS fallback and mapping", "src/lib/cms/get-payload.ts, queries.ts, page-data.ts, defaults/*"),
        ("Cache invalidation", "src/payload/with-admin-group.ts, src/payload/hooks/revalidate-site.ts, src/lib/cms/revalidate-site.ts"),
        ("Contact integration", "src/components/landing/get-in-touch.tsx, src/app/api/contact/route.ts, src/lib/contact-form.ts"),
        ("Media integration", "src/lib/cms/storage-url.ts, resolve-media-url.ts, next.config.ts, middleware.ts"),
    ], [2700, 6660], font_size=9.2)
    add_para(doc, "Prepared from the repository working tree at X:/dev/Genetico on 12 Aug 2026. Secrets and local environment values were intentionally excluded.", color=MUTED, italic=True)

    doc.core_properties.title = "Genetico Engineering Onboarding Guide"
    doc.core_properties.subject = "Codebase map, architecture, data flow, and developer workflow"
    doc.core_properties.author = "Codex"
    doc.core_properties.comments = "Generated from repository inspection."
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()

import { cache } from "react";
import fs from "node:fs/promises";
import path from "node:path";
import { createHash } from "node:crypto";
import matter from "gray-matter";
import { remark } from "remark";
import gfm from "remark-gfm";
import { resolveStaticAssetUrl } from "@/lib/assets/cdn";
import { resolveCdnImageUrl } from "@/lib/assets/image";
import { COLLECTIONS, COLLECTION_ORDER } from "@/lib/constants/collections";
import { STATIC_ROUTE_ITEMS } from "@/lib/constants/routes";
import { ECOSYSTEM_APPS } from "@/lib/constants/apps";
import { processVideoDirectives, injectVideoEmbeds } from "@/lib/utils/videoEmbeds";
import { enforcePublicUrls } from "@/lib/security/markdown-rendering";
import { articleMarkdownHtml, HeadingIdOverrideError } from "@/lib/content/markdown-renderer";
import { classifyContent, isPublicContent, MAX_SEARCHABLE_TEXT_LENGTH } from "@/lib/content/taxonomy";
import { discoverRelatedContent } from "@/lib/content/search";

const CONTENT_ROOT = path.join(process.cwd(), "content");
const WORDS_PER_MINUTE = 220;
const CONTENT_DIAGNOSTICS_PREFIX = "[content]";
const reportedContentDiagnostics = new Set();
const TOPIC_STOP_WORDS = new Set([
  "about",
  "against",
  "also",
  "and",
  "archive",
  "article",
  "asthortera",
  "because",
  "build",
  "built",
  "from",
  "into",
  "journal",
  "record",
  "reltroner",
  "studio",
  "that",
  "their",
  "there",
  "this",
  "through",
  "with",
  "worldbuilding",
]);

function toDateValue(value) {
  if (!value) return 0;

  const parsed = new Date(value);
  const timestamp = parsed.getTime();
  return Number.isNaN(timestamp) ? 0 : timestamp;
}

function normalizeDateString(value) {
  if (!value) return "";

  if (value instanceof Date) {
    return value.toISOString().split("T")[0];
  }

  return String(value);
}

function normalizeStringList(value) {
  if (!value) {
    return [];
  }

  if (Array.isArray(value)) {
    return [...new Set(value.map((item) => String(item).trim()).filter(Boolean))];
  }

  const normalizedValue = String(value)
    .trim()
    .replace(/^\\?\[/, "")
    .replace(/\\?\]$/, "");

  return [
    ...new Set(
      normalizedValue
        .split(",")
        .map((item) => item.trim().replace(/^['\"]|['\"]$/g, ""))
        .filter(Boolean)
    )
  ];
}

function stripMarkdown(source) {
  return source
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/`[^`]*`/g, " ")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, " ")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/^>\s?/gm, "")
    .replace(/^#{1,6}\s+/gm, "")
    .replace(/<[^>]+>/g, " ")
    .replace(/[\*_~>#|]/g, " ")
    .replace(/\s+([,.;:!?])/g, "$1")
    .replace(/\s+/g, " ")
    .replace(/^[^a-z0-9]+/i, "")
    .trim();
}

function getWordCount(source) {
  const plainText = stripMarkdown(source);

  if (!plainText) {
    return 0;
  }

  return plainText.split(/\s+/).filter(Boolean).length;
}

function getReadingTime(source) {
  return Math.max(1, Math.round(getWordCount(source) / WORDS_PER_MINUTE));
}

function getSummaryText(description, source) {
  if (description) {
    return description;
  }

  const plainText = stripMarkdown(source);

  if (!plainText) {
    return "";
  }

  if (plainText.length <= 180) {
    return plainText;
  }

  return `${plainText.slice(0, 177).trimEnd()}...`;
}

export function decodeHtmlEntities(value) {
  return String(value || "")
    .replace(/&#x([0-9a-f]+);/gi, (_, hex) => {
      try { return String.fromCodePoint(parseInt(hex, 16)); } catch { return ""; }
    })
    .replace(/&#([0-9]+);/g, (_, dec) => {
      try { return String.fromCodePoint(parseInt(dec, 10)); } catch { return ""; }
    })
    .replace(/&amp;/g, "&")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&apos;/g, "'")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&nbsp;/g, " ");
}

function slugifyText(value) {
  return String(decodeHtmlEntities(value))
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/&[a-z0-9#]+;/g, " ")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "") || "section";
}

function normalizeTopicValue(value) {
  return String(value || "").trim().toLowerCase();
}

function toTitleCase(value) {
  return String(value)
    .split(/[-\s]+/)
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1).toLowerCase())
    .join(" ");
}

// Dimensions are pinned to verified bytes and applied only on these articles.
const articleImageDimensions = new Map([
  ["factions/aurastelia.md", new Map([
    ["/resource-assets/c2a277c994666888e0d41850e5ea08ab2621c109cf93915e130c3db3a90e0124/images/aurastelia1.webp", [1024, 1536]],
    ["/resource-assets/8248aa17496891a0f00a3858d71fd13d02ec61a650561fd27af2ffed1519a08f/images/aurastelia2.webp", [1024, 1536]],
    ["/resource-assets/f3a5f6218574db4f833342d5f5ebe0bdd46d6e9c1ff9004a6a72807b3487d898/images/aurastelia3.webp", [1024, 1024]],
    ["/resource-assets/329a3e2c51a5cb3491bb150f0820184679fd347326650ccd04e6fb807c317146/images/aurastelia-rhythm-heaven.webp", [1402, 1122]],
    ["/resource-assets/5ac44f599cd511238ca245c32070d260463526cebcb9906b047e7a328ff27e02/images/aurastelia-aurora-resonance.webp", [1254, 1254]],
    ["/resource-assets/cd27a26f72f337e6b3944a9e3aab2e8b7ff0bc5870eacdf0ca7e228ebf13f1bb/images/aurasteliaball.webp", [1254, 1254]],
  ])],
  ["factions/reltronland.md", new Map([
    ["/resource-assets/6382d5dd0a7af60083dbc93457b343526230d9cd6de060cd3deef6846e9fc04f/images/reltronland4.webp", [1402, 1122]],
    ["/resource-assets/b51fcee8d5d7b3ec665953daf205215253319617b6d7b1247c407bd9f1ad034b/images/reltronland1.webp", [1792, 1024]],
    ["/resource-assets/4ba478ec8a607cdf2f2b0851d94c3143bf527e8a6c56874fc3906d45c2b40be3/images/reltronland2.webp", [1792, 1024]],
    ["/resource-assets/7052884d825525d7f72d54724db2ce6258613b33093f84643f00b57994c33071/images/reltronland5.webp", [1536, 1024]],
    ["/resource-assets/c999b665e9d7b14d876e2911274e681792589d7f5a1314938b4c607666f88dcd/images/landing-page.webp", [1536, 1024]],
    ["/resource-assets/33886c1e1f65f494427150361f92095bd315522cd44873b5830d6bb27219ff1e/images/reltronepolis123.webp", [1024, 1536]],
    ["/resource-assets/e4e14c08175d3205c894e521f8e255f0dcbdffe4aa016b33aa033c3ceec7980d/images/reltronland-rhythm-heaven.webp", [1536, 1024]],
    ["/resource-assets/11be864e946cf9118dd36831237eab219fec94966927a00f08cd0226a65087aa/images/reltronlandball.webp", [1254, 1254]],
  ])],
  ["organizations/reltronland-space-command.md", new Map([
    ["/resource-assets/a802095ccfd5e20c1387ce36d96e8168364d36433e2134af4efeaf8c65ebeee6/images/quantum-supercruisers.webp", [1024, 1024]],
    ["/resource-assets/ed9695e5d0d9d1b804b02382bee56ec3b8ebfac4080ef913f946bdf1cf1bfb51/images/tron-prime-capital-ships.webp", [1536, 1024]],
    ["/resource-assets/c5d0f77339ba6b282004732ef0369f973f819d0c9d73bee57a713e7d68c816a4/images/elite-interceptor-wings.webp", [1024, 1024]],
    ["/resource-assets/5951a4af233ea5130fcef814d869e1f8e6f6eb4d9723896f605ceee427dda801/images/astralis-colossus-stations.webp", [1024, 1536]],
    ["/resource-assets/736b953029d926d4491f150dbd003709e17c01682cf5c2efb1e4cea6a8c9aec0/images/voidfront-surveillance-probes.webp", [1536, 1024]],
  ])],
  ["technologies/tda-twin-digital-atom.md", new Map([
    ["/resource-assets/a88645d29a8cdae426cf771740e9f72f7b1156fb294ddf9abc18a0e7df30ab0f/images/tda-tetration-thrm.webp", [1024, 1536]],
    ["/resource-assets/102d5a339ed15d252688a4c6fb4d801ae7c37d073f7a862ad48b2a0ee1a31324/images/tda-rsc-integration.webp", [1024, 1536]],
  ])],
]);

function decorateContentHtml(contentHtml, headings, imageDimensions) {
  let decorated = contentHtml;

  decorated = decorated
    .replace(/<blockquote>/g, '<blockquote class="archive-quote">')
    .replace(/<hr\s*\/?>(?:\n)?/g, '<hr class="archive-divider" />')
    .replace(/<img /g, '<img loading="lazy" class="editorial-inline-media" ')
    .replace(/<table>([\s\S]*?)<\/table>/g, '<div class="archive-table-wrap"><table class="archive-table">$1</table></div>')
    .replace(
      /<blockquote class="archive-quote">\s*<p>\[!(NOTE|ARCHIVE|TIMELINE|REFERENCE)\]\s*([\s\S]*?)<\/p>\s*<\/blockquote>/gi,
      (_, variant, body) => {
        return `<aside class="archive-callout" data-variant="${String(variant).toLowerCase()}"><p class="archive-callout-label">${toTitleCase(variant)}</p><div>${body}</div></aside>`;
      }
    );

  decorated = decorated.replace(/\b(src|href)=["']([^"']+)["']/gi, (match, attribute, url) => {
    const resolvedUrl = resolveStaticAssetUrl(url);

    if (!resolvedUrl || resolvedUrl === url) {
      return match;
    }

    return `${attribute}="${resolvedUrl}"`;
  });

  if (imageDimensions) {
    decorated = decorated.replace(/<img\s[^>]*\ssrc="([^"]+)"[^>]*>/g, (tag, src) => {
      const dimensions = imageDimensions.get(src);
      if (!dimensions || /\s(?:width|height)=/.test(tag)) return tag;
      const [width, height] = dimensions;
      return tag.replace('<img ', `<img width="${width}" height="${height}" `);
    });
  }

  return { contentHtml: decorated, headings };
}

function extractTopicTokens(...values) {
  const tokens = values
    .filter(Boolean)
    .flatMap((value) =>
      String(value)
        .toLowerCase()
        .split(/[^a-z0-9]+/)
        .map((token) => token.trim())
        .filter((token) => token.length > 2 && !TOPIC_STOP_WORDS.has(token))
    );

  return [...new Set(tokens)];
}

function getSharedValues(leftValues, rightValues) {
  const rightSet = new Set(rightValues);
  return leftValues.filter((value) => rightSet.has(value));
}

function buildRelationshipLabel(currentEntry, candidate, sharedTags) {
  if (sharedTags.length > 0) {
    return `Shared topic · ${toTitleCase(sharedTags[0])}`;
  }

  if (
    currentEntry.category &&
    candidate.category &&
    normalizeTopicValue(currentEntry.category) === normalizeTopicValue(candidate.category)
  ) {
    return `Shared category · ${candidate.category}`;
  }

  if (
    currentEntry.type &&
    candidate.type &&
    normalizeTopicValue(currentEntry.type) === normalizeTopicValue(candidate.type)
  ) {
    return `Shared record type · ${candidate.type}`;
  }

  if (currentEntry.collection === candidate.collection) {
    return `${COLLECTIONS[candidate.collection].title} archive`;
  }

  return "Associated archive record";
}

function formatTitleFromSlug(slug) {
  return slug
    .split("-")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function resolveContentImagePath(image) {
  if (!image) {
    return null;
  }

  const normalizedImage = String(image).trim();

  if (!normalizedImage) {
    return null;
  }

  if (!normalizedImage.startsWith("/")) {
    return normalizedImage;
  }

  return resolveCdnImageUrl(normalizedImage);
}

function getContentDiagnosticLocation(error) {
  if (!error?.mark) {
    return "";
  }

  const line = Number.isInteger(error.mark.line) ? error.mark.line + 1 : null;
  const column = Number.isInteger(error.mark.column) ? error.mark.column + 1 : null;

  if (line && column) {
    return `:${line}:${column}`;
  }

  if (line) {
    return `:${line}`;
  }

  return "";
}

function reportContentDiagnostic(collection, fileName, error, phase = "frontmatter parsing") {
  const location = getContentDiagnosticLocation(error);
  const reason = error?.reason || error?.message || "Unknown content pipeline error";
  const diagnosticKey = `${phase}:${collection}/${fileName}${location}:${reason}`;

  if (reportedContentDiagnostics.has(diagnosticKey)) {
    return;
  }

  reportedContentDiagnostics.add(diagnosticKey);

  console.error(
    `${CONTENT_DIAGNOSTICS_PREFIX} ${phase} failed for ${collection}/${fileName}${location}: ${reason}`,
  );
}

function reportCollectionDiagnostic(collection, error, phase = "collection registry") {
  const reason = error?.message || "Unknown collection pipeline error";
  const diagnosticKey = `${phase}:${collection}:${reason}`;

  if (reportedContentDiagnostics.has(diagnosticKey)) {
    return;
  }

  reportedContentDiagnostics.add(diagnosticKey);
  console.error(`${CONTENT_DIAGNOSTICS_PREFIX} ${phase} failed for ${collection}: ${reason}`);
}

async function readParsedContentFile(collection, fileName, filePath) {
  try {
    const source = await fs.readFile(filePath, "utf8");
    const { data, content } = matter(source);

    return {
      source,
      data,
      content,
    };
  } catch (error) {
    reportContentDiagnostic(collection, fileName, error);
    return null;
  }
}

function normalizeContentSlug(value) {
  const slug = String(value).trim();
  let decoded;
  try { decoded = decodeURIComponent(slug); } catch { throw new Error("Invalid encoded content slug"); }
  if (!decoded || decoded === "." || decoded === ".." || /[\\/;?#\u0000-\u001f]/.test(decoded)) {
    throw new Error("Unsafe content slug or alias");
  }
  return slug;
}

function normalizeFrontmatter(collection, fileName, rawData, content) {
  const fileSlug = fileName.replace(/\.md$/, "");
  const slug = normalizeContentSlug(rawData.slug || fileSlug);
  const aliases = Array.isArray(rawData.aliases) ? rawData.aliases.filter(Boolean).map(normalizeContentSlug) : [];
  const summary = getSummaryText(rawData.description, content);

  if (slug !== fileSlug) {
    aliases.push(fileSlug);
  }

  return {
    ...rawData,
    collection,
    fileName,
    slug,
    aliases: [...new Set(aliases)],
    title: rawData.title || formatTitleFromSlug(slug),
    description: rawData.description || summary,
    summary,
    image: rawData.image || null,
    role: rawData.role || "",
    quote: rawData.quote || "",
    category: rawData.category || "",
    type: rawData.type || "",
    tags: normalizeStringList(rawData.tags),
    date: normalizeDateString(rawData.date),
    modified: normalizeDateString(rawData.modified || rawData.date),
    startDate: normalizeDateString(rawData.startDate),
    endDate: normalizeDateString(rawData.endDate),
    author: rawData.author || "Rei Reltroner",
    published: isPublicContent(rawData),
    ...classifyContent(rawData, `${collection}:${slug}`),
    searchableText: [rawData.role, rawData.quote, rawData.category, rawData.type, stripMarkdown(content)].filter(Boolean).join(" ").slice(0, MAX_SEARCHABLE_TEXT_LENGTH),
    revision: `sha256:${createHash("sha256").update(JSON.stringify(rawData)).update(content).digest("hex")}`,
    readingTime: getReadingTime(content),
    wordCount: getWordCount(content),
  };
}

async function listMarkdownFiles(collection) {
  const config = COLLECTIONS[collection];

  if (!config) {
    throw new Error(`Unknown content collection: ${collection}`);
  }

  const directory = path.join(CONTENT_ROOT, config.contentDir);
  const entries = await fs.readdir(directory, { withFileTypes: true });
  return entries.filter((entry) => entry.isFile() && entry.name.endsWith(".md"));
}

const getCollectionRegistry = cache(async (collection) => {
  const files = await listMarkdownFiles(collection);
  const items = await Promise.all(
    files.map(async (entry) => {
      const filePath = path.join(CONTENT_ROOT, collection, entry.name);
      const parsedFile = await readParsedContentFile(collection, entry.name, filePath);

      if (!parsedFile) {
        return null;
      }

      try {
        const frontmatter = normalizeFrontmatter(
          collection,
          entry.name,
          parsedFile.data,
          parsedFile.content,
        );
        const image = resolveContentImagePath(frontmatter.image);

        return {
          ...frontmatter,
          image,
          filePath,
          route: `${COLLECTIONS[collection].route}/${frontmatter.slug}`,
        };
      } catch (error) {
        reportContentDiagnostic(collection, entry.name, error, "registry normalization");
        return null;
      }
    })
  );

  const validItems = items.filter(Boolean);

  return validItems.sort((left, right) => {
    const publishedDelta = Number(right.published) - Number(left.published);
    if (publishedDelta !== 0) return publishedDelta;

    const dateDelta = toDateValue(right.date) - toDateValue(left.date);
    if (dateDelta !== 0) return dateDelta;

    return left.title.localeCompare(right.title);
  });
});

let cachedAllPublishedEntries = null;
const getAllPublishedEntries = cache(async () => {
  if (cachedAllPublishedEntries) return cachedAllPublishedEntries;
  const entries = await Promise.all(
    COLLECTION_ORDER.map((collection) => getCollectionEntries(collection))
  );

  cachedAllPublishedEntries = entries.flat();
  return cachedAllPublishedEntries;
});

async function getRelatedEntries(entry, limit = 3) {
  const allEntries = await getAllPublishedEntries();
  const toSearchEntry = (item) => ({ ...item, id: `${item.collection}:${item.slug}`, canonicalRoute: item.route });
  const matches = discoverRelatedContent(allEntries.map(toSearchEntry), toSearchEntry(entry), limit);
  return matches.map((candidate) => ({
    title: candidate.title,
    route: candidate.route,
    description: candidate.summary,
    date: candidate.date,
    collection: candidate.collection,
    collectionTitle: COLLECTIONS[candidate.collection].title,
    relationshipLabel: buildRelationshipLabel(entry, candidate, getSharedValues(entry.tags.map(normalizeTopicValue), candidate.tags.map(normalizeTopicValue))),
    tags: candidate.tags.slice(0, 3),
  }));
}

export async function getCollectionEntries(collection, options = {}) {
  const { includeDrafts = false } = options;
  let items;

  try {
    items = await getCollectionRegistry(collection);
  } catch (error) {
    reportCollectionDiagnostic(collection, error);
    return [];
  }

  if (includeDrafts) {
    return items;
  }

  return items.filter((item) => item.published);
}

const collectionEntryResultCache = new Map();

// Historical public fragments, keyed by the exact collection and source file.
const headingIdOverrideEntries = [
  ["blog/astralis-evaluation-framework.md", [
    { level: 1, text: "⚖️ Developer Evaluation Framework", id: "astralis-based-developer-evaluation-framework" },
    { level: 2, text: "🧠 Developer Evaluation Tiers", id: "astralis-developer-ranking" },
  ]],
  ["blog/lorebook-asthortera.md", [
    { level: 3, text: "🌟 Reltronland — A Rebellious Sovereign State", id: "reltronland-the-manifestation-of-astralis-pinnacle" },
  ]],
  ["characters/larson-falkner.md", [
    { level: 2, text: "Layer Three — Existential Preservation Law", id: "layer-three-astralis-preservation-law" },
  ]],
  ["factions/aurastelia.md", [
    { level: 3, text: "B. Reltronland — An Independent Sovereign Peer", id: "b-reltronland-the-soil-of-astralis-manifestation" },
  ]],
  ["factions/fractal-civilizations.md", [
    { level: 2, text: "🌟 Reltronland — A Rebellious Sovereign State", id: "reltronland-the-manifestation-of-astralis-pinnacle" },
  ]],
  ["factions/reltronland-eternal-civilization.md", [
    { level: 1, text: "🌌 RELTRONLAND — LONG-HORIZON CONTINUITY", id: "reltronland-the-eternal-civilization-of-astralis" },
    { level: 2, text: "Example: Researcher", id: "example-astralis-researcher" },
    { level: 2, text: "Example: Colossus Officer", id: "example-astralis-colossus-officer" },
  ]],
  ["factions/reltronland.md", [
    { level: 1, text: "Reltronland — A Rebellious Sovereign State", id: "reltronland-the-manifestation-of-astralis-pinnacle" },
    { level: 2, text: "Illustrative Spending-Tier Table — NCCM Ratified Under V6.5", id: "illustrative-spending-tier-table-shares-not-yet-ratified-under-v6-5" },
    { level: 2, text: "16.12 RSC Decision Principles", id: "16-12-astralis-doctrine" },
    { level: 3, text: "Sovereign Strategic Executor", id: "astralis-sovereign-executor" },
    { level: 3, text: "RSC Strategic Clearance", id: "astralis-clearance" },
    { level: 3, text: "Sovereign Strategic Bonds", id: "astralis-bonds" },
    { level: 3, text: "Colossus Stations", id: "astralis-colossus-stations" },
  ]],
  ["laws/astralis-doctrine-no-donation.md", [
    { level: 1, text: "🟥 The Temple’s No Donation Policy", id: "astralis-doctrine-the-no-donation-policy" },
  ]],
  ["laws/reltronland-three-layer-law.md", [
    { level: 2, text: "Public Law, National Strategic Law, and Existential Preservation Law", id: "public-law-national-strategic-law-and-astralis-preservation-law" },
    { level: 1, text: "V. Layer 3 — Existential Preservation Law", id: "v-layer-3-astralis-preservation-law" },
    { level: 2, text: "Existential Preservation Perspective", id: "astralis-authority-understanding" },
  ]],
  ["organizations/reltronland-aviation-security-authority.md", [
    { level: 2, text: "Red Compass-Star Accent", id: "red-astralis-accent" },
    { level: 2, text: "Layer Three — Existential Preservation Law", id: "layer-three-astralis-preservation-law" },
    { level: 2, text: "Civilizational Research Institute", id: "astralis-institute-of-civilizational-research" },
  ]],
  ["organizations/reltronland-financial-institutions.md", [
    { level: 3, text: "1. Reltronland Financial Resilience Institution", id: "1-afri-astralis-financial-resilience-institution" },
  ]],
  ["organizations/reltronland-space-command.md", [
    { level: 1, text: "12. 🧱 Command Structure & Authorization Hierarchy", id: "12-command-structure-astralis-protocol-hierarchy" },
    { level: 3, text: "👑 Sovereign Strategic Executor", id: "astralis-sovereign-executor-ase" },
    { level: 3, text: "🛡️ Director of Defense Systems", id: "director-of-astralis-defense-systems-ads" },
    { level: 1, text: "13. 🔒 Strategic Protocol Clearance Levels", id: "13-astralis-protocol-clearance-levels" },
    { level: 2, text: "🟪 Level 9 --- Sovereign Strategic Executor", id: "level-9-astralis-sovereign-executor" },
    { level: 3, text: "4. Sovereign Strategic Bond Programs", id: "4-astralis-bond-programs" },
    { level: 2, text: "21.4 🏰 Colossus Stations", id: "21-4-astralis-colossus-stations" },
    { level: 1, text: "24. 📓 RSC Tactical Logs", id: "24-astralis-tactical-logs" },
    { level: 3, text: "Nytherion-Resonance Disruption System", id: "astralis-emp" },
    { level: 3, text: "[ASSET CODE: AC-STX] --- Colossus Stations", id: "asset-code-ac-stx-astralis-colossus-stations" },
    { level: 1, text: "39. 🔐 Classified Information Handling", id: "39-astralis-priority-note" },
  ]],
  ["principles/astralis-capital-doctrine.md", [
    { level: 2, text: "VI. Economic Stewardship and Review", id: "vi-astralis-informed-economic-agents" },
  ]],
  ["technologies/astralis-colossus-stations.md", [
    { level: 1, text: "🏰 COLOSSUS STATIONS — OVERVIEW", id: "astralis-colossus-stations" },
    { level: 1, text: "🏰 COLOSSUS STATIONS — FORTRESS ENGINEERING", id: "astralis-colossus-stations-2" },
    { level: 1, text: "🏰 COLOSSUS STRUCTURAL RESILIENCE DOCTRINE", id: "astralis-colossus-structural-resilience-doctrine" },
    { level: 1, text: "🏰 COLOSSUS STRATEGIC DISTRIBUTION", id: "astralis-colossus-strategic-distribution" },
    { level: 1, text: "🏰 COLOSSUS ATOMIC DIGITAL TWIN SYSTEM", id: "astralis-colossus-atomic-digital-twin-system" },
  ]],
  ["technologies/tda-twin-digital-atom.md", [
    { level: 3, text: "2.3 Station Layer — Colossus Stations", id: "2-3-station-layer-astralis-colossus-stations" },
    { level: 3, text: "RSC Internal Technical Manual — Strategic Clearance ∆–6 and Above", id: "rsc-internal-technical-manual-astralis-clearance-6-and-above" },
  ]],
];
const headingIdOverridesByArticle = new Map(headingIdOverrideEntries);
if (headingIdOverridesByArticle.size !== headingIdOverrideEntries.length) {
  throw new HeadingIdOverrideError("Conflicting article heading ID override configuration");
}

export async function getCollectionEntry(collection, slug) {
  const cacheKey = `${collection}:${slug}`;
  if (collectionEntryResultCache.has(cacheKey)) {
    return collectionEntryResultCache.get(cacheKey);
  }

  let items;

  try {
    items = await getCollectionRegistry(collection);
  } catch (error) {
    reportCollectionDiagnostic(collection, error, "entry lookup");
    return null;
  }

  const entry = items.find((item) => item.slug === slug || item.aliases.includes(slug));

  if (!entry || !entry.published) {
    return null;
  }

  const parsedFile = await readParsedContentFile(collection, entry.fileName, entry.filePath);

  if (!parsedFile) {
    return null;
  }

  try {
    const { transformedMarkdown, placeholders } = processVideoDirectives(parsedFile.content, entry.title);
    const articleIdentity = `${collection}/${entry.fileName}`;
    const headingIdOverride = headingIdOverridesByArticle.get(articleIdentity);
    const imageDimensions = articleImageDimensions.get(articleIdentity);
    const processed = await remark().use(gfm).use(enforcePublicUrls).use(articleMarkdownHtml, {
      slugify: slugifyText, title: entry.title, mediaPlaceholders: [...placeholders.keys()], headingIdOverride,
    }).process(transformedMarkdown);
    const { contentHtml, headings } = decorateContentHtml(processed.toString(), processed.data.articleHeadings || [], imageDimensions);
    const finalContentHtml = injectVideoEmbeds(contentHtml, placeholders);
    const extracted = processed.data.articleIntroduction;
    const decorateFragment = (html) => injectVideoEmbeds(decorateContentHtml(html, [], imageDimensions).contentHtml, placeholders);
    const introduction = {
      ...extracted,
      bodyHtml: decorateFragment(extracted.bodyHtml),
      ...(extracted.leadHtml ? { leadHtml: decorateFragment(extracted.leadHtml) } : {}),
      ...(extracted.titleHtml ? { titleHtml: decorateFragment(extracted.titleHtml) } : {}),
    };
    const relatedEntries = await getRelatedEntries(entry);

    const result = {
      entry,
      contentHtml: finalContentHtml,
      introduction,
      headings,
      relatedEntries,
      redirectTo:
        entry.slug !== slug ? `${COLLECTIONS[collection].route}/${entry.slug}` : null,
    };
    collectionEntryResultCache.set(cacheKey, result);
    return result;
  } catch (error) {
    if (error instanceof HeadingIdOverrideError) throw error;
    reportContentDiagnostic(collection, entry.fileName, error, "content rendering");
    return null;
  }
}

export async function getCollectionStaticParams(collection) {
  const items = await getCollectionEntries(collection);
  return items.map((item) => ({ slug: item.slug }));
}

/**
 * Navigation entries for Ctrl+K. With `includeArchiveEntries: false` only static
 * pages, ecosystem apps and collection indexes are returned; article records are
 * loaded lazily from the shared build-time public index (/api/public-index).
 */
export async function getCommandPaletteEntries({ includeArchiveEntries = true } = {}) {
  const items = await Promise.all(
    COLLECTION_ORDER.map(async (collection) => {
      const config = COLLECTIONS[collection];
      const entries = await getCollectionEntries(collection);

      const staticEntry = {
        name: config.title,
        path: config.route,
        group: config.group,
        description: config.description,
      };

      const contentEntries = entries.map((entry) => ({
        id: `${entry.collection}:${entry.slug}`,
        name: entry.title,
        path: `${config.route}/${entry.slug}`,
        collection: entry.collection,
        canonicalRoute: entry.route,
        published: true,
        classification: entry.classification,
        needsEditorialReview: entry.needsEditorialReview,
        searchableText: entry.searchableText,
        group: config.title,
        description: entry.summary,
        category: entry.category,
        tags: entry.tags,
      }));

      return { staticEntry, contentEntries };
    })
  );

  const ecosystemEntries = ECOSYSTEM_APPS
    .filter((app) => app.status === 'live' && app.name !== 'Future Apps' && app.url !== '#')
    .map((app) => ({
      name: app.name,
      path: app.url,
      group: 'Ecosystem Apps',
      description: app.description,
    }));

  const contentItems = items.flatMap(({ contentEntries }) => contentEntries);
  const archiveItems = items.flatMap(({ staticEntry, contentEntries }) => includeArchiveEntries ? [staticEntry, ...contentEntries] : [staticEntry]);
  const publicRoutes = new Set(contentItems.filter((item) => item.published).map((item) => item.path));
  const staticItems = STATIC_ROUTE_ITEMS.filter((item) => {
    const isArticleReference = Object.values(COLLECTIONS).some((config) => item.path.startsWith(`${config.route}/`));
    return !isArticleReference || publicRoutes.has(item.path);
  });
  const uniqueEntries = new Map();
  for (const item of [...ecosystemEntries, ...staticItems, ...archiveItems]) {
    const previous = uniqueEntries.get(item.path);
    uniqueEntries.set(item.path, previous ? { ...previous, ...item } : item);
  }
  return [...uniqueEntries.values()];
}

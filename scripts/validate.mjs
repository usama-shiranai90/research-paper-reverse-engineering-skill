#!/usr/bin/env node
// Structural checks for the skill pack. No dependencies: `node scripts/validate.mjs`.
// - every skills/<dir>/SKILL.md has frontmatter with `name` (== dir) and `description`
// - name format and description length follow the Agent Skills limits
// - SKILL.md body stays under 500 lines
// - every `references/...` path mentioned in a skill exists
// - every reference file is mentioned somewhere (no orphans)
// - plugin.json and marketplace.json parse and agree on name and version

import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const errors = [];
const fail = (msg) => errors.push(msg);

function readJson(rel) {
  try {
    return JSON.parse(readFileSync(join(root, rel), "utf8"));
  } catch (e) {
    fail(`${rel}: ${e.message}`);
    return null;
  }
}

function frontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/);
  if (!m) return null;
  const fields = {};
  let key = null;
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([a-zA-Z_-]+):\s*(.*)$/);
    if (kv) {
      key = kv[1];
      fields[key] = kv[2] === ">" || kv[2] === "|" ? "" : kv[2];
    } else if (key && /^\s+\S/.test(line)) {
      fields[key] = (fields[key] + " " + line.trim()).trim();
    }
  }
  return { fields, bodyStart: m[0].length };
}

const skillsDir = join(root, "skills");
const skills = readdirSync(skillsDir).filter((d) => statSync(join(skillsDir, d)).isDirectory());
if (skills.length === 0) fail("no skills found under skills/");

for (const dir of skills) {
  const base = join(skillsDir, dir);
  const skillPath = join(base, "SKILL.md");
  if (!existsSync(skillPath)) {
    fail(`skills/${dir}: missing SKILL.md`);
    continue;
  }
  const text = readFileSync(skillPath, "utf8");
  const fm = frontmatter(text);
  if (!fm) {
    fail(`skills/${dir}/SKILL.md: missing YAML frontmatter`);
    continue;
  }
  const { name, description } = fm.fields;
  if (name !== dir) fail(`skills/${dir}/SKILL.md: name "${name}" must equal directory "${dir}"`);
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(name || "") || name.length > 64)
    fail(`skills/${dir}/SKILL.md: name must be lowercase kebab-case, <= 64 chars`);
  if (/anthropic|claude/.test(name || "")) fail(`skills/${dir}/SKILL.md: name may not contain "anthropic" or "claude"`);
  if (!description) fail(`skills/${dir}/SKILL.md: missing description`);
  else if (description.length > 1024)
    fail(`skills/${dir}/SKILL.md: description is ${description.length} chars (max 1024)`);

  const bodyLines = text.slice(fm.bodyStart).split(/\r?\n/).length;
  if (bodyLines > 500) fail(`skills/${dir}/SKILL.md: body is ${bodyLines} lines (keep under 500)`);

  // Collect all markdown text in the skill to resolve references.
  const refDir = join(base, "references");
  const refFiles = existsSync(refDir) ? readdirSync(refDir).filter((f) => f.endsWith(".md")) : [];
  const corpus = [text, ...refFiles.map((f) => readFileSync(join(refDir, f), "utf8"))].join("\n");

  for (const m of text.matchAll(/references\/([A-Za-z0-9_.-]+\.md)/g)) {
    if (!existsSync(join(refDir, m[1]))) fail(`skills/${dir}/SKILL.md: cites missing references/${m[1]}`);
  }
  for (const f of refFiles) {
    const body = readFileSync(join(refDir, f), "utf8");
    for (const m of body.matchAll(/`([a-z0-9-]+\.md)`/g)) {
      const target = m[1];
      const known = refFiles.includes(target) || ["SKILL.md", "STATE.md", "REPORT.md", "README.md", "TRACE.md", "CONTEXT.md", "paper.md"].includes(target)
        || /^(method-spec|assumptions|findings|plan|math|stats|figures-tables|design|code|conformance)\.md$/.test(target);
      if (!known) fail(`skills/${dir}/references/${f}: cites unknown file ${target}`);
    }
    const others = corpus.replace(body, "");
    if (!others.includes(f)) fail(`skills/${dir}/references/${f}: not referenced from SKILL.md or another reference`);
  }
}

const plugin = readJson(".claude-plugin/plugin.json");
const market = readJson(".claude-plugin/marketplace.json");
if (plugin && market) {
  const entry = (market.plugins || []).find((p) => p.name === plugin.name);
  if (!entry) fail(`marketplace.json: no plugin entry named "${plugin.name}"`);
  else if (entry.version && entry.version !== plugin.version)
    fail(`marketplace.json version ${entry.version} != plugin.json version ${plugin.version}`);
}

if (errors.length) {
  console.error(`✖ ${errors.length} problem(s):`);
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}
console.log(`✔ ${skills.length} skill(s) valid; manifests agree.`);

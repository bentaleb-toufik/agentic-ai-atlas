"use strict";
const $ = selector => document.querySelector(selector);
const [t, tags] = JSON.parse($("#translations").textContent);
const locale = document.documentElement.lang;
const number = new Intl.NumberFormat(locale, {maximumFractionDigits: 6});
const fmt = value => number.format(value);
const kinds = ["", "agent", "model", "api", "mcp"];
const params = new URLSearchParams(location.search);
const q = $("#q"), category = $("#category"), price = $("#price"), tools = $("#tools");
let kind = params.get("kind") || "", page = 1, data = [];
if (!kinds.includes(kind)) kind = "";
const label = key => tags[key] || key;
function element(tag, value, cls) {
  const el = document.createElement(tag);
  el.textContent = value;
  if (cls) el.className = cls;
  return el;
}
function card(r) {
  const box = element("article", "", r.kind);
  const title = element("h3", "");
  title.append(element("bdi", r.name));
  const top = element("div", "", "bar");
  top.append(element("small", t[12+kinds.indexOf(r.kind)]), element("bdi", r.provider));
  const id = element("code", r.id.slice(r.kind.length+1));
  id.dir = "ltr";
  box.append(top, title, id);
  const details = element("div", "", "meta");
  if (r.context) details.append(element("span", t[21]+" "+fmt(r.context)));
  if (r.tools) details.append(element("span", t[6]));
  if (r.version) details.append(element("bdi", r.version));
  if (r.kind === "model" && r.price !== "unknown") {
    const cost = element("bdi", fmt(r.input)+" / "+fmt(r.output));
    cost.dir = "ltr";
    const line = element("div", t[22]+" ");
    line.append(cost);
    box.append(line);
  } else if (r.kind === "model") {
    details.append(element("span", t[19]));
  }
  const link = element("a", t[26]+" ↗");
  link.href = r.url;
  link.rel = "noopener noreferrer";
  link.target = "_blank";
  link.setAttribute("aria-label", t[26]+" "+r.name);
  const bottom = element("div", "", "bar bottom");
  bottom.append(element("span", label(r.category)),link);
  box.append(details, bottom);
  return box;
}
function render() {
  const terms = q.value.toLowerCase().trim().split(/\s+/);
  const matches = data.filter(r => (!kind || r.kind === kind) &&
    (!tools.checked || r.tools) && (!category.value || r.category === category.value) &&
    (!price.value || r.price === price.value) && terms.every(s => r.index.includes(s)));
  $("h2").textContent = matches.length ? fmt(matches.length)+" "+t[20] : t[9];
  $("#cards").replaceChildren(...matches.slice(0,page*24).map(card));
  $("#more").hidden = matches.length <= page*24;
  for (const button of $("#kinds").children)
    button.setAttribute("aria-pressed", String(button.value === kind));
  const state = new URLSearchParams();
  for (const [k,v] of Object.entries({q:q.value,kind,category:category.value,price:price.value,
    tools:tools.checked?"1":"",page:page>1?String(page):""})) if(v) state.set(k,v);
  const suffix = state.size ? "?"+state : "";
  history.replaceState(null,"",location.pathname+suffix);
  document.querySelectorAll("nav a").forEach(a => a.href = "../"+a.lang+"/"+suffix);
}
async function start() {
  const [rows, meta] = await Promise.all(["atlas.json","manifest.json"].map(async file => {
    const res = await fetch("../"+file);
    if (!res.ok) throw Error(file);
    return res.json();
  }));
  data = rows;
  for(const r of rows) r.index = [r.name,r.id,r.provider,r.category,label(r.category)].join(" ").toLowerCase();
  $("#stamp").textContent = t[23]+" "+new Date(meta.built).toLocaleDateString(locale,{dateStyle:"medium"})+
    (meta.partialMcp?" · "+t[24]:"");
  for (const key of [...new Set(rows.map(r=>r.category))].sort((a,b)=>label(a).localeCompare(label(b),locale)))
    category.add(new Option(label(key),key));
  kinds.forEach((key,i) => {
    const btn = element("button", t[12+i]+" ");
    btn.append(element("span",fmt(key ? meta.counts[key] : rows.length)));
    btn.type = "button";
    btn.value = key;
    btn.onclick = () => { kind = key; page = 1; render(); };
    $("#kinds").append(btn);
  });
  q.value = params.get("q") || q.value;
  category.value = params.get("category") || "";
  price.value = params.get("price") || "";
  tools.checked = params.get("tools") === "1";
  page = Math.min(100,Math.max(1,parseInt(params.get("page"),10)||1));
  $("form").onsubmit = e => e.preventDefault();
  $("form").oninput = () => {page=1;render();};
  $("form").onreset = () => {kind=""; page=1; setTimeout(render,0);};
  $("#more").onclick = () => {page++;render();};
  render();
}
start().catch(() => { $("h2").textContent = t[10]; });

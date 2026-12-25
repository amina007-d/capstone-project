"""Build the architecture views (C4 and deployment) as Graphviz sources and PNG/SVG.

Run from the repository root:  python docs/architecture/build_views.py
Needs Graphviz (`dot`) on PATH. The .dot files are the editable sources.
"""
import pathlib
import subprocess

OUT = pathlib.Path(__file__).parent
COL = {"person": ("#08427B", "white"), "system": ("#1168BD", "white"), "container": ("#438DD5", "white"),
       "component": ("#85BBF0", "#000000"), "external": ("#8C8C8C", "white"), "store": ("#438DD5", "white"),
       "planned": ("#FFFFFF", "#1F3A5F")}
HEAD = """digraph G {
  graph [rankdir=%s, fontname="Arial", fontsize=11, nodesep=0.45, ranksep=0.6, pad=0.2, newrank=true, labelloc=t];
  node  [shape=box, style="rounded,filled", fontname="Arial", fontsize=10, margin="0.15,0.08", penwidth=1.2];
  edge  [fontname="Arial", fontsize=9, color="#555555", fontcolor="#333333", arrowsize=0.7];
"""


def n(name, kind, title, tech, desc, shape=None):
    fill, font = COL[kind]
    style = '"rounded,filled,dashed"' if kind == "planned" else '"rounded,filled"'
    border = "#1F3A5F" if kind == "planned" else fill
    tline = f'<BR/><FONT POINT-SIZE="8">[{tech}]</FONT>' if tech else ""
    shp = f", shape={shape}" if shape else ""
    dline = f'<BR/><FONT POINT-SIZE="8">{desc}</FONT>' if desc else ""
    return (f'  {name} [fillcolor="{fill}", color="{border}", fontcolor="{font}", style={style}{shp}, '
            f'label=<<B>{title}</B>{tline}{dline}>];\n')


def e(a, b, label, extra=""):
    return f'  {a} -> {b} [label="{label}"{", " + extra if extra else ""}];\n'


def boundary(name, label, body, color="#444444"):
    return (f'  subgraph cluster_{name} {{ label=<<B>{label}</B>>; style="dashed,rounded"; color="{color}"; '
            f'fontsize=10; fontcolor="{color}"; margin=14;\n{body}  }}\n')


def write(stem, src):
    (OUT / f"{stem}.dot").write_text(src, encoding="utf-8")
    for fmt in ("png", "svg"):
        args = ["dot", f"-T{fmt}", "-o", str(OUT / f"{stem}.{fmt}"), str(OUT / f"{stem}.dot")]
        if fmt == "png":
            args.insert(1, "-Gdpi=200")
        subprocess.run(args, check=True)


# 1. System context
ctx = HEAD % "LR"
ctx += n("emp", "person", "Employee", "Person", "Writes prompts that may<BR/>contain personal data", shape="box")
ctx += n("adm", "person", "IT administrator", "Person", "Deploys the gateway,<BR/>installs the extension")
ctx += boundary("org", "Organization (trust boundary: original values stay inside)",
                n("pii", "system", "PII Anonymization Gateway", "Software system",
                  "Finds personal data, replaces it with<BR/>placeholders, restores the answer"), "#1168BD")
ctx += n("gpt", "external", "ChatGPT", "External web service", "Receives only the masked prompt")
ctx += n("hf", "external", "Hugging Face Hub", "External, build time only", "Source of the pinned NER model")
ctx += e("emp", "pii", "writes prompt, reviews detections,\\nreads restored answer")
ctx += e("adm", "pii", "deploys, configures")
ctx += e("pii", "gpt", "masked prompt; reads answer\\nwith placeholders", 'color="#1168BD"')
ctx += e("hf", "pii", "model files at image build\\n(pinned revision)", 'style=dashed')
ctx += "}\n"
write("c4-1-context", ctx)

# 2. Containers
con = HEAD % "LR"
pc = (n("panel", "container", "Extension panel", "Chrome side panel, JavaScript",
        "Compose box, detection review,<BR/>masked preview, restored answer")
      + n("sw", "container", "Service worker", "Chrome MV3, JavaScript",
          "Gateway client; fail-closed;<BR/>keeps session_id in memory")
      + n("cs", "container", "ChatGPT adapter", "Content script, JavaScript",
          "Puts masked text into ChatGPT,<BR/>reads the answer; selectors in config"))
srv = (n("api", "container", "Gateway API", "Python 3.12, FastAPI, uvicorn",
         "/anonymize, /restore, /health;<BR/>detection and pseudonymization")
       + n("model", "container", "NER model files", "WikiNEuRal mBERT, int8 at load",
           "Read-only volume in the image", shape="cylinder")
       + n("map", "store", "Mapping store", "In memory now; Redis + AES-GCM (B-13)",
           "placeholder → original value,<BR/>deleted after 15 min", shape="cylinder"))
con += boundary("org", "Organization network (original values allowed)",
                boundary("pc", "Employee computer: Chrome", pc, "#1168BD")
                + boundary("srv", "Organization server: Docker Compose", srv, "#1168BD"), "#08427B")
con += n("emp", "person", "Employee", "Person", "")
con += n("gpt", "external", "ChatGPT web app", "chatgpt.com", "Page scripts can read its own input box and DOM")
con += e("emp", "panel", "types prompt,\\nreviews")
con += e("panel", "sw", "chrome.runtime\\nmessages")
con += e("sw", "api", "HTTPS JSON:\\noriginal text, session_id", 'color="#08427B"')
con += e("api", "map", "put / get\\n(TTL 900 s)")
con += e("api", "model", "loads once")
con += e("sw", "cs", "masked text only")
con += e("cs", "gpt", "DOM: masked text, send;\\nreads answer", 'color="#1168BD"')
con += "}\n"
write("c4-2-container", con)

# 3. Components of the Gateway API
cmp = HEAD % "TB"
inner = (n("routes", "component", "API routes", "api.py", "Validation (≤ 20,000 chars),<BR/>503 fail-closed, 404 expired")
         + n("det", "component", "Detector", "pseudonymizer.detect",
             "Runs recognizers, resolves overlaps:<BR/>rules win; same-type merge;<BR/>NER ≥ 0.9 beats gazetteer")
         + n("rules", "component", "Rule recognizers", "recognizers.py",
             "IIN/BIN check digit and date, Luhn,<BR/>IBAN mod 97, phone, e-mail")
         + n("gaz", "component", "Name gazetteer", "gazetteer.py", "Kazakh first names + case endings,<BR/>surname after a first name")
         + n("ner", "component", "NER adapter", "ner.py", "WikiNEuRal int8, pinned revision;<BR/>PII_NER=off for tests")
         + n("pseu", "component", "Pseudonymizer / Restorer", "pseudonymizer.py",
             "Typed placeholders &lt;TYPE_n&gt;, one per entity;<BR/>restore and report unknown")
         + n("store", "component", "MappingStore interface", "store.py",
             "put(mapping) → session_id; get(session_id)<BR/>InMemoryStore now, RedisStore later")
         + n("log", "component", "Audit log", "logging", "Counts and types only,<BR/>never text or values"))
cmp += boundary("api", "Container: Gateway API", inner, "#438DD5")
cmp += n("sw", "container", "Service worker", "Extension", "")
cmp += n("model", "container", "NER model files", "", "", shape="cylinder")
cmp += n("redis", "planned", "Redis", "planned, B-13", "", shape="cylinder")
cmp += e("sw", "routes", "POST /anonymize, /restore")
cmp += e("routes", "det", "text")
cmp += e("det", "rules", "")
cmp += e("det", "gaz", "")
cmp += e("det", "ner", "")
cmp += e("ner", "model", "")
cmp += e("routes", "pseu", "text + spans;\\nmasked text + mapping")
cmp += e("routes", "store", "mapping")
cmp += e("routes", "log", "counts, types")
cmp += e("store", "redis", "", "style=dashed")
cmp += "  {rank=same; rules; gaz; ner;}\n}\n"
write("c4-3-component", cmp)

# 4. Deployment and security decisions
dep = HEAD % "LR"
host = (n("gw", "container", "gateway", "Docker container, 1 uvicorn worker",
          "HF_HUB_OFFLINE=1; model baked into image;<BR/>no outbound internet needed")
        + n("rd", "planned", "redis", "Docker container (B-13)", "No disk persistence;<BR/>values AES-GCM, key from env"))
dep += boundary("lan", "Organization network",
                boundary("hostb", "Server or team laptop: Docker Compose", host, "#1168BD")
                + boundary("pcb", "Employee PC", n("chrome", "container", "Chrome + extension", "MV3",
                                                    "Host permissions: chatgpt.com<BR/>and the gateway URL only"), "#1168BD"),
                "#08427B")
dep += n("gpt", "external", "chatgpt.com", "Internet", "")
dep += e("chrome", "gw", "HTTPS inside the network\\n(localhost in the course)")
dep += e("gw", "rd", "internal Docker network", "style=dashed")
dep += e("chrome", "gpt", "masked text only", 'color="#1168BD"')
dep += "}\n"
write("deployment", dep)
print("views written to", OUT)

#!/usr/bin/env python3
"""Generate Operation Galleries for product-ops / infra-ops / automation / security-gov / ai-ml-engineering batch."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASOF = "2026-12-15"


def case_json(
    *,
    id: str,
    domain: str,
    group: str,
    level: str,
    title: str,
    goal: str,
    summary: str,
    sample: str,
    packages: list[str],
    explain: list[tuple[str, str]],
    modify: list[tuple[str, str]],
    limits: str,
    refs: list[str],
    tags: list[str],
    vstatus: str,
    vnote: str,
    install: list[str] | None = None,
    files: list[str] | None = None,
    env: list[str] | None = None,
) -> dict:
    return {
        "id": id,
        "domain": domain,
        "group": group,
        "level": level,
        "title": title,
        "goal": goal,
        "result": {"summary": summary, "sample": sample},
        "setup": {
            "python": ">=3.10",
            "install": install or (["pip install -r requirements.txt"] if packages else ["# 标准库，无需第三方"]),
            "env": env or [],
            "files": files or [],
        },
        "packages": packages,
        "run": f"python examples/{id.replace('-', '_')}.py",
        "input": "无外部输入；数据在脚本内构造。",
        "explain": [{"target": t, "text": x} for t, x in explain],
        "modify": [{"change": c, "how": h} for c, h in modify],
        "limits": limits,
        "refs": refs,
        "tags": tags,
        "kind": "官方能力",
        "verification": {"status": vstatus, "note": vnote, "evidence": f"reports/logs/{id.replace('-', '_')}.log"},
        "related": [],
    }


def write_pkg(
    rel: str,
    *,
    title: str,
    package: str,
    desc: str,
    port: int,
    requirements: str,
    taxonomy: list,
    refs: dict,
    versions: dict,
    cases: list[tuple[dict, str]],
    tasks_md: str,
    sources_md: str,
    mode: str,
):
    dest = ROOT / rel
    (dest / "examples").mkdir(parents=True, exist_ok=True)
    (dest / "content" / "cases").mkdir(parents=True, exist_ok=True)
    (dest / "fixtures").mkdir(parents=True, exist_ok=True)
    (dest / "research").mkdir(parents=True, exist_ok=True)
    (dest / "reports" / "logs").mkdir(parents=True, exist_ok=True)

    (dest / "content" / "meta.json").write_text(
        json.dumps({"title": title, "package": package}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (dest / "content" / "taxonomy.json").write_text(
        json.dumps(taxonomy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (dest / "content" / "refs.json").write_text(
        json.dumps(refs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (dest / "content" / "versions.json").write_text(
        json.dumps(versions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (dest / "requirements.txt").write_text(requirements.rstrip() + "\n", encoding="utf-8")
    (dest / "research" / "TASKS.md").write_text(tasks_md.rstrip() + "\n", encoding="utf-8")
    (dest / "research" / "SOURCES.md").write_text(sources_md.rstrip() + "\n", encoding="utf-8")

    # clear old cases/examples except _gallery_runtime
    for p in (dest / "content" / "cases").glob("*.json"):
        p.unlink()
    for p in (dest / "examples").glob("*.py"):
        if p.name != "_gallery_runtime.py":
            p.unlink()

    rows = []
    for meta, code in cases:
        cid = meta["id"]
        (dest / "content" / "cases" / f"{cid}.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (dest / "examples" / f"{cid.replace('-', '_')}.py").write_text(
            textwrap.dedent(code).lstrip() + ("\n" if not code.endswith("\n") else ""),
            encoding="utf-8",
        )
        st = meta["verification"]["status"]
        rows.append(f"| {cid} | {st} | {meta['verification']['note'][:40]} |")

    verify = f"""# VERIFY：{package}

## 环境

- 日期：{ASOF}
- 模式：{mode}
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
{chr(10).join(rows)}

## 构建

```text
python3 scripts/build_content.py
```
"""
    (dest / "reports" / "VERIFY.md").write_text(verify, encoding="utf-8")

    readme = f"""# {title}

{desc}

验证模式：**{mode}**。案例数：**{len(cases)}**。

## 启动网站

```bash
cd Gallery_Taxonomy/{rel}
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:{port}/
"""
    (dest / "README.md").write_text(readme, encoding="utf-8")
    print(f"wrote {rel} ({len(cases)} cases, mode={mode})")


def tax(domains):
    return domains


# ---------------------------------------------------------------------------
# PACKAGE DEFINITIONS
# ---------------------------------------------------------------------------

def build_spacy():
    pkgs = ["spacy"]
    refs = {
        "spacy-docs": {"title": "spaCy Docs", "url": "https://spacy.io/usage"},
        "spacy-lang": {"title": "Language", "url": "https://spacy.io/api/language"},
        "spacy-matcher": {"title": "Matcher", "url": "https://spacy.io/usage/rule-based-matching"},
        "spacy-displacy": {"title": "displaCy", "url": "https://spacy.io/usage/visualizers"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境探测", "description": "import 与模型可用性。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"]]},
        {"id": "doc", "name": "Doc / Token", "description": "blank 模型下的文档结构。", "color": "mint", "kind": "outcome",
         "groups": [["blank", "blank Language"], ["token", "Token 属性"]]},
        {"id": "rules", "name": "规则匹配", "description": "Matcher / EntityRuler 结构。", "color": "amber", "kind": "outcome",
         "groups": [["matcher", "Matcher"], ["ruler", "EntityRuler"]]},
        {"id": "pipe", "name": "流水线", "description": "组件注册与 pipe 名称。", "color": "blue", "kind": "outcome",
         "groups": [["components", "组件"], ["custom", "自定义"]]},
        {"id": "viz", "name": "可视化", "description": "displaCy HTML。", "color": "rose", "kind": "outcome",
         "groups": [["html", "HTML"]]},
    ])
    formal = "formal：结构/API 分析；缺模型不伪造成功"
    cases = [
        (case_json(id="spacy-import-probe", domain="env", group="probe", level="basic",
                   title="探测本机能否 import spaCy", goal="打印版本或失败原因。",
                   summary="不假装模型已加载。", sample="spacy=...", packages=pkgs,
                   explain=[("import spacy", "先确认包可导入。")], modify=[("版本", "pip show spacy")],
                   limits="不含语言模型。", refs=["spacy-docs"], tags=["probe"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        """探测 spaCy 是否可导入。"""
        def main():
            try:
                import spacy
                print("spacy=", spacy.__version__)
                print("OK: import spaCy")
            except Exception as e:
                print("SKIP: cannot import spaCy:", type(e).__name__, e)
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="blank-language-factory", domain="doc", group="blank", level="basic",
                   title="blank('en') 工厂创建空 Language", goal="不下载模型创建 nlp 并造 Doc。",
                   summary="blank 管道可本地跑。", sample="doc.text=...", packages=pkgs,
                   explain=[("spacy.blank", "无统计模型的 Language。")], modify=[("语言", "blank('zh') 需相应配置")],
                   limits="无 NER/tagger 权重。", refs=["spacy-lang"], tags=["blank"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            nlp = spacy.blank("en")
            doc = nlp("Hello spaCy gallery")
            print("pipes=", list(nlp.pipe_names))
            print("doc.text=", doc.text)
            print("tokens=", [t.text for t in doc])
            assert len(doc) >= 3
            print("OK: blank Language")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="token-attrs-blank-doc", domain="doc", group="token", level="basic",
                   title="检查 blank Doc 的 Token 基础属性", goal="打印 i/text/is_space/is_punct。",
                   summary="结构字段可读。", sample="i=0 text=Hello", packages=pkgs,
                   explain=[("Token", "blank 仍有切词与标志位。")], modify=[("文本", "换输入字符串")],
                   limits="lemma_/pos_ 无模型时为空。", refs=["spacy-lang"], tags=["token"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            nlp = spacy.blank("en")
            doc = nlp("Hello, spaCy!")
            for t in doc:
                print(f"i={t.i} text={t.text!r} is_punct={t.is_punct} is_space={t.is_space}")
            print("OK: token attrs")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="matcher-api-structure", domain="rules", group="matcher", level="intermediate",
                   title="Matcher 规则匹配 Hello", goal="用 ORTH 模式匹配并打印 span。",
                   summary="规则匹配可本地跑。", sample="match Hello", packages=pkgs,
                   explain=[("Matcher.add", "模式是字典列表。")], modify=[("模式", "加 LOWER 等属性")],
                   limits="仅规则，无统计 NER。", refs=["spacy-matcher"], tags=["matcher"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            from spacy.matcher import Matcher
            nlp = spacy.blank("en")
            matcher = Matcher(nlp.vocab)
            matcher.add("HELLO", [[{"ORTH": "Hello"}]])
            doc = nlp("Hello world")
            matches = matcher(doc)
            print("n_matches=", len(matches))
            for mid, s, e in matches:
                print("span=", doc[s:e].text, "rule=", nlp.vocab.strings[mid])
            assert matches
            print("OK: Matcher")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="entity-ruler-patterns", domain="rules", group="ruler", level="intermediate",
                   title="EntityRuler 注入自定义实体", goal="把 Gallery 标为 PRODUCT。",
                   summary="ents 含 PRODUCT。", sample="Gallery PRODUCT", packages=pkgs,
                   explain=[("EntityRuler", "pipe 组件，模式 label+pattern。")], modify=[("label", "改成 ORG 等")],
                   limits="需先 add_pipe。", refs=["spacy-matcher"], tags=["entityruler"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            nlp = spacy.blank("en")
            ruler = nlp.add_pipe("entity_ruler")
            ruler.add_patterns([{"label": "PRODUCT", "pattern": "Gallery"}])
            doc = nlp("Operation Gallery rocks")
            print("ents=", [(e.text, e.label_) for e in doc.ents])
            assert any(e.label_ == "PRODUCT" for e in doc.ents)
            print("OK: EntityRuler")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="pipeline-component-names", domain="pipe", group="components", level="basic",
                   title="检查 pipe_names 与 analyze_pipes", goal="打印组件列表与 analyze 摘要。",
                   summary="结构可检查。", sample="pipe_names=[]", packages=pkgs,
                   explain=[("analyze_pipes", "返回问题/建议结构。")], modify=[("组件", "add_pipe 后再看")],
                   limits="blank 默认无组件。", refs=["spacy-docs"], tags=["pipeline"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            nlp = spacy.blank("en")
            print("pipe_names=", list(nlp.pipe_names))
            analysis = nlp.analyze_pipes(pretty=False)
            print("analysis_keys=", sorted(analysis.keys()))
            print("OK: pipeline names")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="custom-component-register", domain="pipe", group="custom", level="intermediate",
                   title="注册并调用自定义 pipe 组件", goal="@Language.component 给 Doc 设扩展。",
                   summary="自定义组件可本地跑。", sample="doc._.flag=True", packages=pkgs,
                   explain=[("Language.component", "注册工厂名。")], modify=[("扩展", "改 Doc.set_extension")],
                   limits="示例仅内存，不持久化。", refs=["spacy-docs"], tags=["custom"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            from spacy.language import Language
            from spacy.tokens import Doc
            Doc.set_extension("flag", default=False, force=True)
            @Language.component("set_flag")
            def set_flag(doc):
                doc._.flag = True
                return doc
            nlp = spacy.blank("en")
            nlp.add_pipe("set_flag")
            doc = nlp("x")
            print("flag=", doc._.flag)
            assert doc._.flag is True
            print("OK: custom component")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="displacy-html-blank", domain="viz", group="html", level="basic",
                   title="displaCy 渲染依赖树 HTML（无弧也可）", goal="对 blank Doc 调 render(style=dep) 得 HTML 片段。",
                   summary="返回 HTML 字符串。", sample="<div...", packages=pkgs,
                   explain=[("displacy.render", "jupyter=False 返回 str。")], modify=[("style", "ent 需有 ents")],
                   limits="无解析器时依赖弧为空仍可出骨架。", refs=["spacy-displacy"], tags=["displacy"],
                   vstatus="local", vnote=formal),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            from spacy import displacy
            nlp = spacy.blank("en")
            doc = nlp("Hello gallery")
            html = displacy.render(doc, style="dep", jupyter=False)
            print("html_prefix=", html[:80].replace("\\n", " "))
            assert isinstance(html, str) and len(html) > 10
            print("OK: displacy HTML")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="load-pretrained-model-note", domain="env", group="probe", level="advanced",
                   title="尝试 spacy.load 预训练模型（诚实 SKIP）", goal="若无 en_core_web_sm 则说明获取方式，不伪造成功。",
                   summary="有模型则跑；否则 SKIP。", sample="SKIP or OK", packages=pkgs,
                   explain=[("spacy.load", "需要已下载模型包。")], modify=[("模型", "spacy download en_core_web_sm")],
                   limits="本案例不自动下载大模型。", refs=["spacy-docs"], tags=["model"],
                   vstatus="unverified", vnote="缺预训练模型时诚实 SKIP，不标 local 成功"),
         '''
        #!/usr/bin/env python3
        def main():
            import spacy
            name = "en_core_web_sm"
            if not spacy.util.is_package(name):
                print("SKIP: model not installed:", name)
                print("HINT: python -m spacy download", name)
                return 0
            nlp = spacy.load(name)
            doc = nlp("Apple is looking at buying a U.K. startup.")
            print("ents=", [(e.text, e.label_) for e in doc.ents])
            print("OK: pretrained model")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
    ]
    write_pkg(
        "product-ops/spacy",
        title="spaCy Gallery",
        package="spacy",
        desc="面向 spaCy NLP：blank Language、规则匹配、组件与 displaCy（正式/结构优先）。",
        port=4514,
        requirements="spacy>=3.7",
        taxonomy=taxonomy,
        refs=refs,
        versions={"python": ">=3.10", "as_of": ASOF, "packages": {"spacy": ">=3.7"}, "notes": "formal；预训练模型可选"},
        cases=cases,
        tasks_md="# spaCy 任务\n\n- blank 文档与 Token\n- Matcher / EntityRuler\n- 自定义组件\n- displaCy\n- 预训练模型（可选）\n",
        sources_md="# 来源\n\n- https://spacy.io/usage\n- https://spacy.io/api/language\n",
        mode="formal",
    )


def build_graphviz():
    pkgs = ["graphviz"]
    refs = {
        "gv-docs": {"title": "graphviz Python", "url": "https://graphviz.readthedocs.io/"},
        "gv-attrs": {"title": "Attributes", "url": "https://graphviz.org/doc/info/attrs.html"},
        "gv-dot": {"title": "DOT language", "url": "https://graphviz.org/doc/info/lang.html"},
    }
    taxonomy = tax([
        {"id": "basic", "name": "基础图", "description": "Digraph 节点边。", "color": "mint", "kind": "outcome",
         "groups": [["digraph", "有向图"], ["attrs", "属性"]]},
        {"id": "layout", "name": "布局", "description": "rankdir / subgraph。", "color": "amber", "kind": "outcome",
         "groups": [["rank", "方向"], ["cluster", "子图"]]},
        {"id": "render", "name": "渲染", "description": "输出 SVG/PNG/DOT。", "color": "blue", "kind": "outcome",
         "groups": [["svg", "SVG"], ["source", "DOT 源"]]},
        {"id": "labels", "name": "标签", "description": "HTML-like 标签。", "color": "rose", "kind": "outcome",
         "groups": [["html", "HTML 标签"]]},
    ])
    local = "本机实跑（需系统 graphviz 引擎；缺则 SKIP）"
    runtime = '''
        from pathlib import Path
        OUT = Path(__file__).resolve().parents[1] / "fixtures" / "out"
        OUT.mkdir(parents=True, exist_ok=True)
        def require_engine():
            import graphviz
            try:
                graphviz.version()
            except Exception as e:
                print("SKIP: graphviz system engine missing:", e)
                return False
            return True
    '''
    cases = [
        (case_json(id="digraph-nodes-edges", domain="basic", group="digraph", level="basic",
                   title="Digraph 添加节点与边", goal="A→B→C 并打印 source。",
                   summary="DOT 含边。", sample="A -> B", packages=pkgs,
                   explain=[("Digraph.edge", "有向边。")], modify=[("节点", "加更多 edge")],
                   limits="需 graphviz 包。", refs=["gv-docs"], tags=["digraph"],
                   vstatus="local", vnote=local),
         f'''
        #!/usr/bin/env python3
        {runtime}
        def main():
            import graphviz
            g = graphviz.Digraph("G")
            g.edge("A", "B")
            g.edge("B", "C")
            print(g.source)
            assert "A -> B" in g.source
            print("OK: digraph")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="node-edge-attributes", domain="basic", group="attrs", level="basic",
                   title="设置节点形状与边颜色", goal="node shape=box，edge color=blue。",
                   summary="属性写入 DOT。", sample="shape=box", packages=pkgs,
                   explain=[("node/edge attrs", "字典式属性。")], modify=[("颜色", "改 color")],
                   limits="属性名需合法。", refs=["gv-attrs"], tags=["attrs"],
                   vstatus="local", vnote=local),
         '''
        #!/usr/bin/env python3
        def main():
            import graphviz
            g = graphviz.Digraph()
            g.node("A", shape="box", style="filled", fillcolor="lightgrey")
            g.edge("A", "B", color="blue", label="go")
            print(g.source)
            assert "shape=box" in g.source or 'shape="box"' in g.source or "shape = box" in g.source.replace(" ", "")
            print("OK: attrs")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="rankdir-lr-layout", domain="layout", group="rank", level="basic",
                   title="rankdir=LR 左右布局", goal="图属性 rankdir=LR。",
                   summary="源含 rankdir。", sample="rankdir=LR", packages=pkgs,
                   explain=[("graph_attr", "影响整体布局方向。")], modify=[("方向", "TB/BT/RL")],
                   limits="最终几何由引擎决定。", refs=["gv-attrs"], tags=["rankdir"],
                   vstatus="local", vnote=local),
         '''
        #!/usr/bin/env python3
        def main():
            import graphviz
            g = graphviz.Digraph(graph_attr={"rankdir": "LR"})
            g.edges([("1", "2"), ("2", "3")])
            print(g.source)
            assert "LR" in g.source
            print("OK: rankdir")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="subgraph-cluster", domain="layout", group="cluster", level="intermediate",
                   title="cluster 子图分组", goal="cluster_0 包裹两个节点。",
                   summary="subgraph cluster。", sample="subgraph cluster_0", packages=pkgs,
                   explain=[("subgraph", "名称以 cluster 开头可画框。")], modify=[("标签", "subgraph attr label")],
                   limits="嵌套层数过多可读性差。", refs=["gv-dot"], tags=["cluster"],
                   vstatus="local", vnote=local),
         '''
        #!/usr/bin/env python3
        def main():
            import graphviz
            g = graphviz.Digraph()
            with g.subgraph(name="cluster_0") as c:
                c.attr(label="group")
                c.node("A")
                c.node("B")
                c.edge("A", "B")
            g.edge("B", "C")
            print(g.source)
            assert "cluster_0" in g.source
            print("OK: cluster")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="render-svg-file", domain="render", group="svg", level="intermediate",
                   title="render 输出 SVG 文件", goal="渲染到 fixtures/out/simple.svg。",
                   summary="生成 SVG 或诚实 SKIP。", sample="simple.svg", packages=pkgs,
                   explain=[("Digraph.render", "调用系统 dot。")], modify=[("format", "png/pdf")],
                   limits="需安装 graphviz 系统包。", refs=["gv-docs"], tags=["render"],
                   vstatus="local", vnote=local, files=["fixtures/out/"]),
         f'''
        #!/usr/bin/env python3
        {runtime}
        def main():
            import graphviz
            if not require_engine():
                return 0
            g = graphviz.Digraph(format="svg")
            g.edge("start", "end")
            out = g.render(filename=str(OUT / "simple"), cleanup=True)
            print("out=", out)
            assert Path(out).exists()
            print("OK: render svg")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="source-from-dot-string", domain="render", group="source", level="basic",
                   title="Source 从 DOT 字符串构建", goal="graphviz.Source 解析并打印。",
                   summary="Source 可用。", sample="hello", packages=pkgs,
                   explain=[("Source", "已有 DOT 文本时用。")], modify=[("DOT", "改节点名")],
                   limits="语法错误会在 render 时暴露。", refs=["gv-dot"], tags=["source"],
                   vstatus="local", vnote=local),
         '''
        #!/usr/bin/env python3
        def main():
            import graphviz
            src = graphviz.Source("digraph { hello -> world }")
            print(src.source)
            assert "hello" in src.source
            print("OK: Source")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="html-like-labels", domain="labels", group="html", level="intermediate",
                   title="HTML-like 节点标签", goal="用 <> 标签表格式标签。",
                   summary="源含 TABLE。", sample="<TABLE>", packages=pkgs,
                   explain=[("label=<...>", "HTML-like 标签。")], modify=[("单元格", "加 TR/TD")],
                   limits="需严格尖括号语法。", refs=["gv-attrs"], tags=["html"],
                   vstatus="local", vnote=local),
         '''
        #!/usr/bin/env python3
        def main():
            import graphviz
            g = graphviz.Digraph()
            g.node("n", label="<<TABLE><TR><TD>Hi</TD></TR></TABLE>>")
            print(g.source)
            assert "TABLE" in g.source
            print("OK: html label")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
        (case_json(id="pipe-dot-bytes", domain="render", group="svg", level="advanced",
                   title="pipe 获取渲染字节流", goal="format=plain 或 svg 的 pipe()。",
                   summary="返回 bytes/str 或 SKIP。", sample="b'...'", packages=pkgs,
                   explain=[("pipe", "不写文件拿输出。")], modify=[("format", "svg/png")],
                   limits="需系统引擎。", refs=["gv-docs"], tags=["pipe"],
                   vstatus="local", vnote=local),
         f'''
        #!/usr/bin/env python3
        {runtime}
        def main():
            import graphviz
            if not require_engine():
                return 0
            g = graphviz.Digraph()
            g.edge("a", "b")
            data = g.pipe(format="svg")
            print("type=", type(data), "n=", len(data))
            assert data and (b"svg" in data.lower() or "svg" in str(data).lower())
            print("OK: pipe")
            return 0
        if __name__ == "__main__":
            raise SystemExit(main())
        '''),
    ]
    write_pkg(
        "product-ops/graphviz",
        title="Graphviz Gallery",
        package="graphviz",
        desc="Python graphviz：Digraph、布局、渲染与 HTML 标签。",
        port=4515,
        requirements="graphviz>=0.20",
        taxonomy=taxonomy,
        refs=refs,
        versions={"python": ">=3.10", "as_of": ASOF, "packages": {"graphviz": ">=0.20"}, "notes": "需系统 graphviz"},
        cases=cases,
        tasks_md="# Graphviz 任务\n\n- Digraph / 属性\n- 布局与 cluster\n- render / pipe\n- HTML-like 标签\n",
        sources_md="# 来源\n\n- https://graphviz.readthedocs.io/\n",
        mode="local_preferred",
    )


if __name__ == "__main__":
    # Part 1 only — remaining packages appended below via exec of part2
    build_spacy()
    build_graphviz()
    print("part1 done — run part2")

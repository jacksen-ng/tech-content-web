"""Generate the two-section system diagram for tech-content-web.

Section 1: the guided-writing input flow (memo -> brief -> outline -> draft -> human edit).
Section 2: the five internal agents.

Rendering notes: direction is TB so the two clusters stack vertically; the
in-row arrows use constraint=false so all five step nodes stay on one rank
(one horizontal row); a single invisible edge pulls cluster 2 below cluster 1.
"""

from diagrams import Cluster, Diagram, Edge
from diagrams.onprem.client import User
from diagrams.programming.flowchart import (
    Document,
    ManualInput,
    PredefinedProcess,
    Preparation,
)

FONT = "Noto Sans CJK JP"

graph_attr = {
    "fontname": FONT,
    "fontsize": "22",
    "labelloc": "t",
    "nodesep": "1.0",
    "ranksep": "1.1",
    "pad": "0.5",
    "dpi": "150",
    "bgcolor": "white",
}

node_attr = {
    "fontname": FONT,
    "fontsize": "12",
}

edge_attr = {
    "fontname": FONT,
    "color": "#8a7a5c",
    "penwidth": "1.6",
}

cluster_attr = {
    "fontname": FONT,
    "fontsize": "15",
    "style": "rounded",
    "bgcolor": "#f8f6f1",
    "color": "#d8d2c4",
    "margin": "18",
}

with Diagram(
    "執筆支援システム 全体構成",
    filename="system_diagram",
    show=False,
    direction="TB",
    graph_attr=graph_attr,
    node_attr=node_attr,
    edge_attr=edge_attr,
):
    with Cluster(
        "1. 入力：新規執筆（テーマ・経験・メモ）／既存記事の改善（貼り付けで不足点を分析）のいずれにも対応",
        graph_attr=cluster_attr,
    ):
        human = User("人による編集\n編集・部分採用・経験追加\n再生成（最終判断は作者）")
        draft = Document("Markdown 下書き\nツール・版・検証日・手順\nコード・適用範囲を明示")
        outline = Preparation("構成案\n動機・試行・選定理由・結果\n再現条件・限界を確認")
        brief = Document("ブリーフ\n主題・読者・目的・課題\n解決策・ゴールを整理")
        memo = ManualInput("経験・メモ／\n既存下書き")

        human << Edge(constraint="false") << draft
        draft << Edge(constraint="false") << outline
        outline << Edge(constraint="false") << brief
        brief << Edge(constraint="false") << memo

    with Cluster("2. システム内部構成（5つのエージェント）", graph_attr=cluster_attr):
        content = PredefinedProcess("ContentAgent\nBrief・構成案・本文の生成")
        style = PredefinedProcess("StyleAgent\n媒体の文章表現を参照")
        knowledge = PredefinedProcess("KnowledgeAgent\n事実・根拠の確認")
        analysis = PredefinedProcess("AnalysisAgent\n文章構成の分析")
        main = PredefinedProcess("MainAgent\n対話・執筆全体の進行管理")

    memo >> Edge(style="invis") >> main

# Design — 053

- Tables: full article-column width, horizontal scroll inside a wrapper when wider; 1.5px rule
  above the header and below the last row, 1px rule under the header, no vertical or inner row
  borders, header weight 600, tabular numerals; alignment from the GFM delimiter row (`---:`).
  Article font unchanged (`--font-editorial`).
- Notice row: same band style as the existing feedback bar (`border-b`, `bg-ink-surface/45`),
  `text-sm`, lucide `CircleAlert` 16px. Shown only when not streaming and the article is not empty.

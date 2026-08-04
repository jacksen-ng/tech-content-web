# System diagrams

`system_diagram.png` is generated from `system_diagram.py` using the
[mingrammer/diagrams](https://github.com/mingrammer/diagrams) library.
Rendering runs inside Docker (never on the host), with `graphviz` and
`fonts-noto-cjk` installed so Japanese labels render correctly.

Regenerate:

```bash
docker build -t tcw-diagrams docs/diagrams
docker run --rm -v "$(pwd)/docs/diagrams:/work" tcw-diagrams python system_diagram.py
```

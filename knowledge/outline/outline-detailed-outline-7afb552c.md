---
id: outline-detailed-outline-7afb552c
usage_tags:
- outline
- category:detailed-outline
- source:prompt-pack-220
guardrails_refs: []
---

Pattern Features:
- output:outline
- source:prompt-pack-220
- task:detailed-outline

Writing Moves:
- 要求：
- 根据用户提供的卷大纲内容和之前内容（其中卷大纲内容是用户的卷大纲内容1加上卷大纲内容2，之前内容是用户的之前内容1加上之前内容2加上之前内容3），为每个章节扩展故事情节，扩展的章节数量由用户指定。同时，相关章节中的内容也被视为之前内容。
- 忽略长度限制；为从卷大纲内容扩展的每个章节生成详细的故事情节。

Guardrails:
- 用户提供的所有情节点必须完全展开；生成不得提前停止。

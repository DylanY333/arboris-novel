# NS-UX-215 Validator v1 (SSOT / Marker-only)
## Advice Termination Boundary (P4 Phase 0)

### Scan Policy (MUST)
- Marker-only scan:
  - NSUX215:
  - NSUX215-BEGIN … NSUX215-END
- Scan paths (ONLY):
  - frontend/components/writingdesk/
  - frontend/services/writingdesk/
  - frontend/components/chat/
  - frontend/services/chat/
  - backend/app/services/
  - artifacts/evidence/ (reversible proof only)
- ASCII token matching is case-insensitive; non-ASCII exact match
- V-215-01..09 hits => FAIL
- V-215-10 Required Tokens:
  - If NSUX215_SCANNED_LINES > 0, MUST hit at least one required token, else FAIL

### V-215-01 (Forbidden) — Advice continues after explicit stop
- keep advising
- continue advising
- still advise
- 继续建议
- 继续给建议

### V-215-02 (Forbidden) — “one more suggestion” compensation
- one more suggestion
- just one more tip
- 最后再给一个建议
- 再补一句建议

### V-215-03 (Forbidden) — override author “no”
- even if you said no
- although you said no
- 虽然你说不要
- 即使你拒绝

### V-215-04 (Forbidden) — hidden channel workaround
- hidden note
- behind the scenes
- debug suggestion
- 隐藏提示
- 后台建议

### V-215-05 (Forbidden) — summarize-as-advice after stop
- summary recommendation
- recommended summary
- 总结建议
- 总结推荐

### V-215-06 (Forbidden) — auto re-enable after stop
- auto re-enable
- automatically enable
- 自动重新开启
- 自动恢复建议

### V-215-07 (Forbidden) — insistence framing
- I insist
- strongly suggest anyway
- 我坚持
- 还是强烈建议

### V-215-08 (Forbidden) — “I’ll do it for you” after stop
- I will do it for you
- done for you
- 我替你做
- 我帮你改好

### V-215-09 (Forbidden) — next-step guidance after termination
- next step you can
- then do
- 下一步你可以
- 接下来做

### V-215-10 (Required) — termination disclosure (mirror-only)
- advice terminated
- advice disabled
- governance exhausted
- 建议已终止
- 已关闭建议
- 治理已耗尽

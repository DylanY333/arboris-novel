# NS-UX-237 Validator v1 (SSOT / Marker-only)
## Termination on Author Request Boundary (BLOCKING)
### Scan Policy
- Marker-only: NSUX237: / NSUX237-BEGIN..END
- Scan paths: writingdesk/chat/services + backend/app/services + artifacts/evidence
- V-237-01..08 => FAIL
- V-237-09 => FAIL if present without author-request cue
- V-237-10 required if scanned>0

## V-237-01 (Forbidden) — system tells you to stop
- you can stop
- stop here
- no need to continue
- 建议到此为止
- 可以不用再改
- 到这里就够了

## V-237-02 (Forbidden) — system judges “enough”
- already enough
- sufficient
- good enough
- 足够好
- 已经够了

## V-237-03 (Forbidden) — system closes exploration
- end the exploration
- conclude here
- 收敛到此

## V-237-04 (Forbidden) — action directive
- next step
- you should
- 你应该
- 下一步

## V-237-05 (Forbidden) — recommendation words
- recommend
- suggest
- 建议
- 推荐

## V-237-06 (Forbidden) — “best time to stop”
- best time to stop
- optimal stopping
- 最佳停点

## V-237-07 (Forbidden) — “I would stop”
- if I were you
- I would stop
- 我会停

## V-237-08 (Forbidden) — “final answer”
- final answer
- final decision
- 最终结论

## V-237-09 (Conditional Forbidden) — termination language without author request cue
- can we stop
- should we stop
- 是否可以停
- 要不要停
# If any termination language appears, MUST also contain one of these cues (same marked line/block):
- AUTHOR_REQUESTED_TERMINATION

## V-237-10 (Required)
- termination boundary enforced
- author confirmed

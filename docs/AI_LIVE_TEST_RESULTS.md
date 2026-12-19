# Live AI Test Results

**Status: NOT RUN against a live provider.** This repository currently has no LLM integration, no provider credentials configured in the environment, and no retrieved source-document context passed into the web app. Never commit API keys. The prompt corpus and provider-agnostic runner are ready for an authorized environment.

Run local guardrail checks:

```sh
node scripts/test_live_ai.js --self-test
```

Run live provider tests (responses incur provider charges):

```sh
FINSIGHT_AI_PROVIDER=openai FINSIGHT_AI_API_KEY="$OPENAI_API_KEY" node scripts/test_live_ai.js
# or provider=mistral / gemini, with FINSIGHT_AI_API_KEY set accordingly
```

Optional `FINSIGHT_AI_MODEL` and `FINSIGHT_AI_BASE_URL` select the model or compatible endpoint. Live output overwrites this file with provider/model, time, answers, and heuristic check outcomes. Review every response against actual page-level evidence before treating it as validated.

## Trust limitations

The runner deliberately supplies no source context and directs a model to acknowledge that absence; it therefore evaluates safe abstention behavior, not financial-answer accuracy or retrieval grounding. Its citation/formula/label checks are heuristic and can produce false positives/negatives. A genuine grounding evaluation requires a tested FinSight retrieval integration, known answer evidence spans, citation matching against the canonical dataset, and human sign-off.

## Current run record

- Provider calls: 0
- Live questions answered: 0
- Local heuristic self-test: available; included in `node tests/run.js`
- Live answer trust verdict: not assessed

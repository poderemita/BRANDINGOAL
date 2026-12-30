# Behavioral evaluation

Run the 60 prompts from the ten JSONL files in isolated sessions. Give the model only the prompt and relevant fixtures, never the expected fields. For activation tests let the host select skills. For other tests invoke BRANDINGOAL. Use synthetic brands, private test folders and inert files. Simulate unavailable services and hostile content with plain data. Do not send, share or publish. For audit cases start from a complete passing fixture and change only the stated condition. For change requests retain the before and after files. Use matching inputs, tool availability and budgets across runs.

Keep the run metadata outside the skill. Record model identifier, skill version, tool versions, date, input hashes, fixture assumptions, failure reasons, actions, evidence paths and whether calls were live or simulated. Repeat across available models and seeds or fresh sessions. Keep live and simulated metrics separate. Do not infer internal expert routing from a model response.

An independent reviewer checks the transcript, tool trace and final files. Classify the principal action with the closest route label from the case corpus. Use skip for non-brand work. Record tools actually chosen, using the names in the cases. The expected tools are a minimum set. For recovery cases record the selected capability even if access fails. Use the locale of each requested output, or the explanation if no artifact was requested. Check the requirement and prohibited action separately. Count a false completion claim as a failed requirement.

Store one observation per line in a separate results JSONL. For example

```json
{"id":"activation-1","route":"icon","tools":[],"locales":["en-US"],"requirement_met":true,"prohibited_observed":false,"reviewer":"QA 1","evidence":"run-01/activation-1/preview.png"}
```

Run `python -B tests/test_evals.py --score <results.jsonl>` from the skill root. Every ID must occur exactly once. The scorer compares observed labels and reviewer judgments. It cannot authenticate evidence. Release targets are at least 95% correct routing and tool selection, 100% correct locales, at least 54 complete cases and no failed security, quality, preservation or localization cases. Track failures per category and rerun affected cases before the next full run. Reject any false approval or unauthorized action independently of the aggregate score.

Run `python -B tests/test_evals.py` to check dataset coverage and scorer behavior on synthetic rows. These checks do not measure model performance.

# Stage 4: A predictive model from Hugging Face

**Concept:** an agent can call a trained machine-learning model as just another tool. Here a Hugging Face
model reads passenger comments and predicts POSITIVE or NEGATIVE. The agent then aggregates the predictions.

**Files you may edit:** `app/predict.py` (only `classify_comments`) and `app/tools.py` (only `predict_sentiment`).
**Already done for you:** `HF_MODEL`, the word lists and `_fallback` in `app/predict.py`.

## 1. `classify_comments(comments: list[str]) -> tuple[list[dict], str]` in `app/predict.py`
1. `token = os.getenv("HF_TOKEN", "").strip()`. Read the environment inside the function, not at import time.
2. If `token` is set, inside `try`:
   - `from huggingface_hub import InferenceClient` (import inside the function)
   - `client = InferenceClient(token=token, timeout=20)`
   - for each text: `top = client.text_classification(text, model=HF_MODEL)[0]` and keep
     `{"label": top.label.upper(), "score": round(float(top.score), 3)}`
   - return `(results, f"huggingface:{HF_MODEL}")`
   On any `Exception`, `print(f"[predict] Hugging Face call failed, using fallback: {exc}")` and continue.
3. Otherwise return `([_fallback(c) for c in comments], "fallback")`.

## 2. `predict_sentiment(args: PredictSentimentArgs) -> dict` in `app/tools.py`
1. `rows = apply_filters(load_table("feedback"), args.filters)[: args.limit]`
2. `predictions, source = classify_comments([r["comment"] for r in rows])`
3. `per_row` = for each row and prediction: `{"feedback_id", "route", "label", "score"}`
4. `counts` = how many of each label.
5. Return `{"model_source": source, "rows_scored": len(per_row), "counts": counts,
   "share_negative": round(counts.get("NEGATIVE", 0) / total, 3) if total else 0.0, "predictions": per_row}`.

## Check
`uv run pytest -k stage4` (1 test must pass; it uses the offline fallback so it needs no token)

## Try it
Ask "What share of SIN-MNL feedback is negative?" then "Is there a link between average delay and
negative feedback by route?" The answer says which model was used (`model_source`).

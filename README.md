# Voice-engine

A local-first, configurable voice agent engine. Speak to it, it understands, decides, acts on your data, and answers back in speech.

**No API keys. No cloud calls. Runs offline on a CPU laptop.**

> **Status: in development.** Sections marked _(planned)_ are not built yet. Results tables are filled in only with measured numbers.

## What it is

A general engine plus swappable **domain packs**. The engine never changes. A pack (one YAML file plus your data) defines what the agent talks about: appointment booking, restaurant reservations, property search, and so on.

```
mic -> VAD -> ASR -> NLU -> Dialogue manager -> Tools (your data) -> reply -> TTS -> speaker
                     intent + slots   state + decision     action
```

| Layer | File | Job |
|---|---|---|
| Speech in | `engine/asr.py` | audio to text (faster-whisper) |
| Understanding | `engine/nlu.py` | text to intent and slots |
| Decision | `engine/dialogue.py` | state and slots to next action and reply |
| Action | `engine/tools.py` | query a table, book a slot, save a record, FAQ lookup |
| Speech out | `engine/tts.py` | text to audio (Piper) |

## Design choices

- **Rule-based plus small ML, not an LLM.** Deliberate: it runs offline, is private, is fast on CPU, and every decision can be inspected and measured.
- **Domain words never appear in engine code.** They live in the pack's `domain.yaml`.
- **Each layer is independent.** ASR and TTS know nothing about the agent, so a fine-tuned or hosted model can be swapped in without touching the rest.
- **Retrieval, not generation.** Knowledge questions are answered by BM25 retrieval over the pack's documents, then a reply template.

## Domain pack

```
packs/booking/
  domain.yaml   # business info, intents + examples, slots, flows, data mapping, vocabulary
  data.csv      # your data
  faq/          # optional documents for knowledge questions
```

`domain.yaml` sections: `business`, `intents`, `slots`, `flows`, `data`.

## Quick start _(planned)_

```
git clone <this repo>
cd voice-engine
pip install -r requirements.txt
python setup.py            # downloads speech models once
python run.py --pack packs/booking
```

Text-only mode (no audio needed):

```
python agent_text.py --pack packs/booking
```

## Roadmap

- [ ] Text-only engine driven by `domain.yaml`
- [ ] Second pack proving the engine is domain-agnostic
- [ ] Speech in (faster-whisper) and out (Piper), VAD
- [ ] Evaluation: WER, intent accuracy, slot F1, task success, latency
- [ ] RAG over pack documents (BM25)
- [ ] Custom vocabulary hints for ASR
- [ ] Optional ASR fine-tuning for a domain
- [ ] Browser mic UI and Docker packaging
- [ ] Hinglish support (script normalisation, number words, code-switched ASR)
- [ ] Multi-tenant API (optional)

## Evaluation _(to be filled with measured results)_

| Metric | Baseline | After tuning |
|---|---|---|
| ASR word error rate (real recordings) | | |
| WER on domain terms and numbers | | |
| Intent accuracy (on ASR output) | | |
| Slot F1 (on ASR output) | | |
| Task success (scripted calls) | | |
| End-to-end latency (CPU) | | |

Test sets use real recordings kept separate from any synthetic training data.

## Known limitations

- Off-script phrasing can fail; the agent falls back to asking the user to repeat.
- CPU-only latency is a few seconds per turn on small models.
- Not for medical advice or sensitive personal data. Sample packs use made-up data only.

## Tech

Python, faster-whisper, Silero VAD, Piper, scikit-learn, dateparser, rank_bm25, SQLite, FastAPI.

## License

Choose one (e.g. MIT) and add a `LICENSE` file.

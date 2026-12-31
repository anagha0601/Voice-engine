# Restaurant Voice Host

[MIT License](LICENSE) | Built for the Twilio Voice AI Hackathon (Track 1: Voice AI Agent)

**Call a restaurant and get a host that listens carefully.** A voice agent answers a real phone number, books tables, takes takeaway orders and answers questions about the menu, and it asks a clarifying question only when a caller's words could mean two different orders.

> **Status: in development.** Sections marked _(planned)_ are not built yet. The results table is filled in only with measured numbers.

**Try it:** call `+1 XXX XXX XXXX` _(number added at submission)_

## What it does

- Answers the phone and holds a natural conversation about a (made-up) Indian restaurant, Spice Route Kitchen
- Searches the menu by category, vegetarian, spice level, price and gluten-free
- Checks availability and books or cancels tables for parties of 1 to 6
- Takes takeaway orders
- Answers questions about hours, parking, allergies and policies from a FAQ (retrieval)
- Hands off to a human for large groups, complaints, or after repeated misunderstandings

## What makes it different: it knows when it is unsure

Most voice agents guess. This one detects ambiguity in what the caller said and asks only when the readings lead to different outcomes.

| Phenomenon | Example | Readings |
|---|---|---|
| PP attachment | "chicken tikka with naan" | comes with naan, or add a naan |
| Coordination scope | "vegetarian starters and desserts" | (vegetarian starters) and desserts, or vegetarian (starters and desserts) |
| Negation scope | "no spicy dishes or nuts" | no (spicy dishes or nuts), or no spicy dishes only |
| Quantifier scope | "two naans for each person" | two in total, or two per person |
| Reference / ellipsis | "make it spicy", "same for him" | which item or person |
| Phone-speech repair | "none" vs "naan", "Friday, no, Saturday" | ASR confusions and self-corrections |

**Clarification policy:** a question is asked only when the candidate readings would change the order, the price or the booking. Otherwise the agent proceeds, so callers are not over-questioned.

Also included _(planned)_: spoken-form normalisation ("half past seven", phone numbers in words), phonetic fuzzy matching of dish names, filler-word and self-correction handling, and replies written to be spoken (short sentences, numbers phrased for speech).

## Architecture

```
Caller (phone)
   |
Twilio phone number
   |  Conversation Relay: speech recognition, text-to-speech, turn-taking
   v
Server (Python, WebSocket)
   |-- Ambiguity layer: parse, detect readings, clarification policy
   |-- LLM (tool calling)
   |       tools: search_menu, check_table, book_table, cancel_booking,
   |              place_takeaway, lookup_faq, handoff_to_human
   |-- Guardrails: every booking and order is validated in plain code
   v
SQLite (menu, tables, bookings, orders)   FAQ passages (retrieval)
Call logs and transcripts -> evaluation script
```

**Design rule:** the LLM never changes data directly. It can only act through tools, and the tools check every request.

## Setup _(planned)_

```
git clone <this repo>
cd restaurant-voice-host
pip install -r requirements.txt
cp .env.example .env     # add your Twilio and LLM keys
python load_data.py      # builds the SQLite database from the CSVs
python server.py
```

Then expose the server publicly (a tunnel while developing, a hosted deployment for the submission) and point your Twilio number's voice settings at it.

Environment variables: Twilio account credentials, the LLM provider key, the public server URL.

## Data

All data is made up: `menu.csv` (30 dishes), `tables.csv` (free tables by day and time) and `faq.md` (policies). No real customer data is stored.

## Evaluation _(to be filled with measured results)_

Test set: 100 ambiguous and 100 unambiguous utterances with gold readings, plus scripted booking and ordering calls.

| Metric | Without ambiguity layer | With ambiguity layer |
|---|---|---|
| Ambiguity detection precision | n/a | |
| Ambiguity detection recall | n/a | |
| Wrong-order rate | | |
| Task success (scripted calls) | | |
| Clarification questions per call | | |
| Time to first spoken reply | | |

## Known limitations

- Speech recognition errors on dish names can still cause misunderstandings; the agent confirms before booking or ordering.
- Reply speed depends on the LLM and the network.
- Not for allergy guarantees or medical advice. The agent refers allergy questions to staff.
- English only for now. Hindi-English is future work.

## Roadmap

- [ ] Twilio number answering with a simple reply
- [ ] Menu search, table booking and cancellation
- [ ] Takeaway orders and FAQ retrieval
- [ ] Guardrails, handoff and call logging
- [ ] Ambiguity detector and clarification policy
- [ ] Spoken-form normalisation and phonetic repair
- [ ] Evaluation set and results
- [ ] Public deployment, demo video, architecture write-up
- [ ] Future: Hindi-English, other businesses through swappable configuration, offline speech stack

## Tech

Python, Twilio Conversation Relay, an LLM with tool calling, spaCy, SQLite, rank_bm25, FastAPI.

## License

MIT. See `LICENSE`.

# stripe-docs-answer-bot

A searchable library of Stripe payments docs for an answer bot. It splits 37 sources (30 docs pages and 7 stripe-python modules) into pieces and stores them in one ChromaDB collection, `stripe_docs`, saved on disk in `chroma_db/`. Search uses ChromaDB's default embedding model.

Every piece carries two labels: `status` (`current` or `older`) and `source_page`. `current` means PaymentIntents, and `older` means the legacy Charges API.

## Piece count per status

| status | sources | pieces |
|---|---|---|
| current | 27 | 45 |
| older | 10 | 10 |
| **total** | **37** | **55** |

There are more pieces than sources because longer pages are split into several pieces. `load.py` prints these piece counts after every load, read back from the saved collection.

## Run it

Use Python 3.12. On Python 3.15, installing ChromaDB picked an old release that does not import.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python load.py     # split and load the 37 sources, print the counts
python check.py    # check counts, tags and search results
python ask.py "how do I accept a payment from a customer?"
```

The first run downloads the embedding model (about 80 MB). `chroma_db/` is not in git, so run `load.py` once after cloning. Running it again replaces the collection.

`ask.py` searches `current` pages only. Use `--top` to change the number of results from 5.

## The chatbot

`chat.py` answers developer questions from this library, using `qwen4:35b-a3b-dflash2-nvfp4` in Ollama on your own machine.

```sh
ollama pull qwen4:35b-a3b-dflash2-nvfp4    # 36.7 GB, needs Ollama 0.40.22 or later
python chat.py                             # start chatting
python chat.py "how do I refund part of a payment in Go?"
python chat.py --verbose                   # also show how each source was judged
```

What happens to each question:

1. **Is it about building with Stripe?** If not, the bot says it cannot help and points to general chatbots.
2. **Which pages solve it?** The bot finds up to 7 `current` pages and reviews each one, including its code. Being current is not enough: if no page solves the problem, the bot does not guess. It suggests another chatbot, such as Claude, and asks the developer to send the Stripe team feedback about the missing docs. `older` pages are never used: `search()` always applies `status = current` inside the ChromaDB query.
   If the developer wants to save a card and take no payment today, code puts the page about saving a card first and rejects a first reply whose code creates a payment.
3. **Answer one slice.** Each slice is written from one page and cites it. Typing `continue` gives the next slice, from the next page that helps.
4. **Check the draft.** Plain code rejects legacy Charges calls, API names and card numbers that are not on the cited page, Python imports it doesn't recognise, repeats and broken Python. The model then checks that the code does what was asked. After two failed drafts the page is skipped.

Code is written in the language the developer asks for, and Python otherwise. `sdks.py` holds the official call style for Node.js, Go, Ruby, PHP, Java and C#. The bot remembers the language until the developer names another.

`python check_bot.py` tests all of this against the real model. Name groups to run only those, for example `python check_bot.py rules current links`, which needs no model.

### Launch question accuracy

**Decision (2026-12-28): no-go for merchants until a reviewer signs off.** The reply that could cost a shop's customer money is fixed. Asked to keep a card on file today and bill it next month (R03), the bot used to give code that charges the card today. It now saves the card with a SetupIntent.

It becomes a go when:

1. Question R03 passes `python check_launch.py R03` five times in a row, and a full run still scores 20/20. **Met on 2026-12-28:** R03 passed 5 of 5, and the full run scored 20/20. Both were repeated after every later change to the bot, with the same result.
2. A reviewer who didn't make the fix reads the replies and signs it off. **Not done yet.**

This decision covers answer quality only. The bot also needs somewhere to run before merchants can use it.

On 2026-12-28 the bot was asked 20 launch questions with known right answers. An answer is correct when its first reply has the key call and settings.

| | before | after |
|---|---|---|
| correct | 10/20 | 20/20 |
| used an `older` source | 0/20 | 0/20 |
| traced in Langfuse | 20/20 | 20/20 |

The fixes added missing steps to 10 current pages, checked against the live Stripe docs, and tightened the bot's instructions. The same 20 questions were used to find the gaps, so expect less on new ones. The held-out score below is the better guide.

**Four full runs before the R03 fix, 2026-12-28.** Same code, questions and model each time:

| set | run 1 | run 2 | run 3 | run 4 | lowest | highest |
|---|---|---|---|---|---|---|
| launch | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| reworded | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 |
| held-out | 6/10 | 6/10 | 6/10 | 6/10 | 6/10 | 6/10 |

No answer was outdated and every one was traced. The same questions failed each time: R03, R18, H05, H08, H09 and H10. The bot runs at temperature 0, so steady scores are expected. They show the result repeats, not that the bot is right on other questions. The wording of 9 of the 40 replies still changed between runs.

**After the fixes.** One full run after each change, with no outdated answers and every one traced:

| change | launch | reworded | held-out | held-out misses |
|---|---|---|---|---|
| R03: save the card first when no payment is wanted today | 20/20 | 10/10 | 8/10 | H08, H10 |
| Reject card numbers the cited page doesn't list | 20/20 | 10/10 | 8/10 | H08, H10 |
| Answer in words on a retry if the page has no code, and reject unknown Python imports | 20/20 | 10/10 | 8/10 | H09, H10 |
| Tell the bot not to discuss a rejected draft in its next one | 20/20 | 10/10 | 9/10 | H10 |

On the final version, R03, H08 and H09 also passed 5 of 5 on their own. H09 did that in the version before too and still failed the full run, so a miss is still possible. H10 has not been worked on.

H01, H08 and H09 were used to make or test these fixes, so 9/10 is not an independent score. The independent score is the 6/10 below.

**Held-out questions: 6/10 before the fixes.** This is the independent test. The 10 questions and their `must_include` items were written from the docs pages before the bot was asked any of them, and weren't changed afterwards. The score is from run 1. The four misses in those runs:

| # | asked about | what happened |
|---|---|---|
| H05 | charging 500 yen | Right code (`amount=500`, `jpy`), but it didn't explain that yen has no cents. The mildest miss. |
| H08 | testing a card with too little money | Run 1 gave a test card number, `4000000000000999`, that isn't in the docs. Later runs gave no number. The `testing` page has the right one. |
| H09 | the event for a failed payment | Runs 1 to 3 said the docs don't name it, and run 4 declined to answer. `payments/handling-payment-events` names it. |
| H10 | removing a saved card | Declined to answer. Only `stripe/_payment_method.py` covers it, with a signature and no example. |

Run 1's replies are in [`evidence/launch-check-run1.md`](evidence/launch-check-run1.md). Once these questions are used to fix the bot, they stop being held-out, so write new ones for the next independent score.

#### How the launch check works

```sh
python check_launch.py            # all 40 questions, about 9 minutes
python check_launch.py Q02 R03    # only these
```

It needs Ollama, plus Langfuse with its keys in `.env`. Without Langfuse, no question counts as traced and the check fails.

1. **Load.** It reads `launch_questions.csv`: the 20 launch questions (`Q01` to `Q20`), 10 reworded ones (`R02` to `R20`) and 10 held-out ones (`H01` to `H10`). Each row has the known right answer, the pages we expect, and `must_include`, the key call and settings a reply needs. It stops if a question is missing.
2. **Ask.** Each question goes to the bot in a new chat. Only the first reply counts, not what follows `continue`. If the bot fails on a question, it still gets a row, marked not correct.
3. **Score.** A reply is correct when it has every `must_include` item. Items are separated by `;`, and `|` means either one will do. The source line under a reply doesn't count towards the score.
4. **Check the trace.** It reads each trace back from Langfuse. Traced means the trace arrived and has a source page and status. Outdated means the cited page, or any page the search returned, is tagged `older`. An outdated answer can't be correct.
5. **Report.** It prints the totals and saves every reply in [`evidence/launch-check.md`](evidence/launch-check.md). It exits with 1 unless the launch questions are all correct and traced, with none outdated. The reworded and held-out scores are printed but don't change that.

**Where the numbers come from.** The "before" score was marked by hand, by reading each reply. The "after" score comes from the script. Its scoring agreed with all 100 replies marked by hand, but the `must_include` items were written after those replies had been read, so the launch and reworded scores aren't an independent test. The held-out score is.

**What the script can't see.** It checks that the right items are there, not that everything else in the reply is right. Read the replies before signing off. For example, earlier replies to Q03 and Q04 passed with a small mistake in the extra detail.

### Traces in Langfuse (optional)

With Langfuse keys in `.env`, the bot prints a trace link after every reply. A trace shows the pages searched, each model call with its prompt, tokens and time, and any rejected drafts. Without keys, tracing is off and the bot works the same.

```sh
LANGFUSE_BASE_URL=http://localhost:3000
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
```

Each trace also logs the cited page as `source_page`, `source_status`, `source_score` and `source_url`, or `none` when the bot declined to answer. The status is read from ChromaDB. The score is 1 minus the search distance, so higher is a closer match. Each trace has an `outcome`: `answered`, `missing_docs`, `off_topic` or `no_question`. Filter on `missing_docs` to find questions that need new pages in the library. The `search-docs` step logs the ChromaDB filter and the score of every result.

**[See the recorded evidence](evidence/README.md)**: seven real questions with the source logged for each, how every page was judged, and the timings. `python export_evidence.py` records a new set.

![A Langfuse trace of the saved card question](evidence/trace-d3f8a2d6.png)

`.env` is not in git. Traces hold full questions and answers, so keep the address on a Langfuse you control.

Limits to know about:

- "Current" means current in `data/stripe_docs_slice.md`, pulled in December 2026. The bot does not read the live docs. When a page is retired, change its status there and run `load.py`. The bot refuses to start if the two disagree.
- Four manifest paths no longer open on docs.stripe.com. The bot keeps their `source_page` labels and links to the new addresses, listed in `MOVED` in `bot.py`.
- The design note planned `llama3.1:8b` with the top 5 chunks in one prompt. This bot uses the Qwen model and writes each answer from one page instead.
- The model can still be wrong. Test generated code before using it.

## Key instructions given to Claude Code

Quoted from the prompt, with its original wording:

> build a searchable stripe docs library which will split and load all 37 information for the bot with the power of ChromaDB's default embedding model

> each piece status can be either current or older and it saves records to its One chromaDB collection called stripe_docs. Status must be from pages manifest tag, and ensure both status and source page is saved with every piece.

> Make sure it prints the piece count per statuf after loading so it can compare it against total number of pieces

> If a developer wants to know how to accept customer payment, check it against the library such as payments/accept-a-payment and provide the right pages near top with correct status.

## What the check found

`check.py` confirms that all 37 `source_page` values are stored, that the status counts add up to the total, and that every piece's status matches the manifest. It then asks four developer questions and looks for the right page in the top 5 `current` results:

| question | expected page | rank |
|---|---|---|
| how do I accept a payment from a customer? | `payments/accept-a-payment` | 1 |
| how do I charge a customer's saved card when they come back to buy again? | `payments/save-and-reuse` | 1 |
| how do I take the payment now but only capture it when the order ships? | `payments/place-a-hold-on-a-payment-method` | 1 |
| how do I refund part of a payment in python? | `refunds` | 1 |

**Why the `current` filter is always on.** When we tested with both statuses searched, the refund question returned `legacy/charges/refund-a-charge` (`older`) first and `refunds` second. For the saved card question, 3 of the top 5 results were `older`. The old pages repeat the developers' wording almost exactly, so distance alone can favour them.

## Why an outdated page can win, and the rules that stop it

**Cause.** Search scores wording, not age. The old Charges pages contain sentences almost identical to the questions developers ask, so without a status filter they rank high or first. A lower distance is a closer match:

| question | closest sentence on the old page | closest passage on the current page | top result with no filter |
|---|---|---|---|
| how do I refund part of a payment in python? | "To refund part of a payment in Python, pass the charge ID..." 0.124 | 0.334 | `legacy/charges/refund-a-charge` (`older`) |
| how do I charge a customer's saved card when they come back to buy again? | "To charge a saved card... when they come back to buy..." 0.170 | 0.397 | `payments/save-and-reuse`, but 3 of the top 5 are `older` |
| how do I take the payment now but only capture it when the order ships? | "To take the payment now but capture it when the order ships..." 0.153 | 0.340 | `payments/place-a-hold-on-a-payment-method`, with an `older` page third |

We reproduced this with the filter off. The bot itself already filtered on `current`, and none of its 15 Langfuse traces from before this change contained an `older` page. The gaps were that `ask.py` and `search()` could still return old pages, and that the logged status was fixed text rather than read from ChromaDB.

**Rules.**

1. `status = current` always runs as a filter inside the ChromaDB query. No option turns it off.
2. Among current pages, the best match ranks first, and a page must also solve the question before the bot cites it.
3. Old pages are never shown to anyone.
4. If no current page answers, the bot suggests another chatbot, such as Claude, and asks the person to send the Stripe team feedback about the missing docs.
5. The repo owner decides what is current, in the manifest in `data/stripe_docs_slice.md`.
6. Every answer's source, status and match score are logged in Langfuse, so they can be checked before the answer is trusted.

**Who does what when a wrong page wins.**

- **Finds the cause: the repo owner, with Claude Code.** Opens the Langfuse trace first and reads `source_page`, `source_status` and the `search-docs` results. Then compares them with an unfiltered search, using the command below.
- **Signs off the fix: a reviewer other than the person who made it.** Before launch, runs `python check.py` and `python check_bot.py`, asks the reported question again, and confirms that the new trace shows `source_status: current` and the right page. The bug stays open until they do.

`ask.py` can't turn the filter off, so the owner queries ChromaDB directly. This is for diagnosis only, and its output is never shown to developers:

```sh
python - "how do I refund part of a payment in python?" <<'EOF'
import sys
from library import open_collection
found = open_collection().query(query_texts=[sys.argv[1]], n_results=5)
for meta, distance in zip(found["metadatas"][0], found["distances"][0]):
    print(f"{distance:.3f} [{meta['status']}] {meta['source_page']}")
EOF
```

A question such as "process customer refund request" is answered from the current `refunds` page. Refunding by an old charge ID has no current page, so it gets the message in rule 4. `python check_bot.py current scope tickets` tests these rules.

The recorded evidence was made before this change, so its no-answer message has the earlier wording and its traces have no score.

## Why vector search and not keyword search

The design note asked for vector search in the first build. To see whether keyword search would have done just as well, we ran BM25, a standard keyword ranking method, over the 43 pieces the library had at the time.

| search | expected page | keyword rank | vector rank |
|---|---|---|---|
| how do I charge a customer's saved card when they come back to buy again? | `payments/save-and-reuse` | 2 | 1 |
| how do I refund part of a payment in python? | `refunds` | 2 | 1 |
| how do I give a buyer some of their money back? | `refunds` | not in top 5 | 1 |
| `authentication_required` | `declines/codes` | 1 | 2 |
| `pm_card_visa` | `payments/payment-methods` | 1 | 1 |

These ranks are for `current` pages only. The first two questions come from `check.py`; the other three searches were added for this comparison.

**Where keyword search helps.** It is good at exact names. For `authentication_required` it returned only the two current pieces that contain the code. Vector search put a page that never mentions it first.

**Where it falls short.** It matches words, not meaning:

- The saved card question shares "customer", "come" and "back" with `declines/codes`, so keyword search put that page first, just ahead of the right one.
- "Charge" appears in 9 of the 10 `older` pieces. With both statuses searched, keyword search put `legacy/charges/saving-cards-with-customers` well ahead of everything else for that question. Vector search still put `payments/save-and-reuse` first.
- "Give a buyer some of their money back" never says "refund", so keyword search missed the `refunds` page.

**Why vector search fits this bot.** Developers ask in their own words, which often differ from the docs' words. The gap is small when the wording is close: keyword search also got the right page into the top 5 for all four `check.py` questions. This is a small test, so it supports the choice but does not settle it. Vector search does not replace the `current` filter either, as the refund result above shows. If developers often search for exact codes, combining both methods would be a sensible next step.

## How pages are split

- Paragraphs and code blocks are packed into pieces of up to 500 characters, including the page title that starts each piece. The model ignores text past 256 tokens, so pieces stay under that.
- Code blocks stay whole unless one is over 500 characters. Those are divided at blank lines.
- Pieces do not overlap.
- The status comes from the manifest in `data/stripe_docs_slice.md`, never from the wording of the text. Loading stops if a page's own status line disagrees with the manifest.

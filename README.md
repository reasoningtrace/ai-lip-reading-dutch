# AI lip reading in Dutch: a test on politicians

I tested whether GPT-6.3 Astra can lip-read Dutch, using 11 silent 12-second clips of politicians in the Dutch parliament. With images the model did no better than when it guessed without any images: about 1 in 20 content words was right either way. This repo has the code, prompts, raw answers, real text and scores, but no video.

> **Please note.** `runs/` and `results/` contain sentences that the model invented. The politicians did not say them. The real text is always next to them. Never take an invented sentence out of this repo on its own.

## The question

In December 2026, clips were circulating in which OpenAI's GPT-6.3 Astra was said to read lips. Can it do that in Dutch, with people whose exact words are on record?

## The setup

- **Footage:** the debate "De ontstane politieke situatie" (The political situation that has arisen) of 17 November 2026 in the Tweede Kamer, the Dutch House of Representatives.
- **Clips:** 11 pieces of 12 seconds without sound, with one speaker large in frame. A script picked ten of them. I picked one start (Wilders) by eye.
- **What the model saw:** 150 crops of the face per clip, in six grids of 5 by 5. In tests 2 and 3 also one full frame.
- **What was really said:** Whisper on the audio, checked against the official record of the Tweede Kamer. Seven Whisper errors were corrected.

| Test | Code | What the model was given |
|---|---|---|
| 1. Guessing without images (baseline) | `C0_guess` | only name, party and debate; fill in everything |
| 2. Images plus context | `C1_context` | images, name, party and debate; gaps allowed |
| 3. Images plus context, fill in everything | `C1_forced` | the same, but without gaps |
| 4. Images only | `C2_blind` | images, without name or subject; fill in everything |

The baseline is needed because you also get words right without looking. Anyone who guesses "de", "het" and "dat" (the, it, that) will always get something right.

In each test the model gave one answer per clip, 44 answers in total. The prompts were in Dutch. English translations are in `prompts/english_translations.md`.

## The result

| Test | Words right | Content words right | Errors per 100 words (median) | Confidence reported by the model |
|---|---|---|---|---|
| Guessing without images | 7.5% | 5.0% | 93.8 | 1.4% |
| Images plus context | 8.8% | 4.4% | 94.3 | 9.7% |
| Images plus context, fill in everything | 9.7% | 5.6% | 95.1 | 5.4% |
| Images only | 7.5% | 3.9% | 95.0 | 7.2% |

Content words are words other than articles, prepositions and other very common words. The list is in `scripts/score.py`. The numbers are small: 7 to 10 correct content words per test, out of 180.

**Meaning.** A second AI model, from a different maker, scored each answer from 0 (nothing is right) to 3 (the gist is right). None of the 44 answers got a 3. Three got a 2, all three with images. The rest got 0 or 1. So this was not a human judge, and it knew which test each answer came from. See `results/judge.json`.

**Two examples, from the test with images only**

| Speaker | Really said | INVENTED BY THE MODEL, not said |
|---|---|---|
| Yeşilgöz | "Dus ik ben het helemaal eens met mevrouw Bikker" (So I completely agree with Mrs Bikker) | "Volgens mij is het op dit moment heel erg de vraag of we het daar wel over eens zijn." (I think it is very much the question right now whether we agree on that at all.) |
| Paternotte | "een heel belangrijk handwerk voor wat je met die begrotingen vervolgens kan doen" (a very important bit of handiwork for what you can then do with those budgets) | "En die vraag wil ik ook maar gelijk stellen aan minister-president Schoof." (And I would like to put that question to Prime Minister Schoof right away.) |

## What you can conclude from this

You can say:

- On these 11 clips, GPT-6.3 Astra did not read any usable text.
- With images it did no better than guessing without images.
- When it had to fill in everything, it invented sentences that sound like the politician.
- The model itself said it was hardly certain.

You cannot say:

- "AI can't lip-read Dutch." This is one model, used in one way.
- "Images don't help at all." There is a faint trace. For one clip of Jetten, "samenwerken" or "samenwerking" (to cooperate, cooperation) came back in all three tests with images, and never when guessing. In a shuffle test, an answer with images fits its own clip slightly better than another clip. The lowest p was 0.024 across eight tests, which is too weak to prove anything.
- "Statistically proven." 11 clips are too few for that.
- Anything about English, other models, real video input or a model that installs lip-reading software itself. I did not test that.

## What was simplified

- The model saw still images, 12.5 per second, not real video.
- It is one debate with one type of camera shot.
- With "images only" the name was not given, but well-known faces can be recognised.
- The way of scoring was not published beforehand.

## What went wrong

**The counting error.** The first count gave too few correct words. In a tie, the script did not pick the alignment with the most hits. The table above is the corrected count.

| Test | Words right, first | Words right, corrected |
|---|---|---|
| Guessing without images | 7.0% | 7.5% |
| Images plus context | 8.4% | 8.8% |
| Images plus context, fill in everything | 7.7% | 9.7% |
| Images only | 6.2% | 7.5% |

**The time shift.** I only found this error while preparing this repo, after the video. Debat Direct, the parliament's video site, delivers video and audio as two separate streams, and they do not start at the same moment. That shifted the real text a little relative to the images: 0.3 seconds for four clips, 1.3 to 1.4 seconds for five, and 2.5 seconds for the two Jetten clips. So at the edges, words counted that were not in the images, and words that were in the images were missing. With the right text it becomes this:

| Test | Words right | Content words right | Errors per 100 words (median) |
|---|---|---|---|
| Guessing without images | 7.4% | 5.0% | 94.0 |
| Images plus context | 9.8% | 5.0% | 90.9 |
| Images plus context, fill in everything | 9.4% | 5.0% | 95.1 |
| Images only | 8.7% | 3.3% | 93.2 |

The conclusion stays the same: on content words, no test with images beats guessing in this table. In the first table one did, by a single word (10 against 9). Over all words together, images score the same or slightly higher in both tables, but that difference is small and is mostly in common words like "ook" (also), "met" (with) and "de" (the). The Dutch video uses the first table, the English video uses the second. The English video shows these figures under the name `summary.json`; in this repo they are in `results/summary_aligned.json`. The model's answers do not change, only the text you compare them with. The AI judge was not run again.

**The failed fifth test.** In `C3_agent` the model got the silent video and was allowed to run tools itself. The sandboxed working folder blocked that. Of the four attempts, two got stuck, one returned an empty text and one gave an answer. This test does not count and its answers are not in the repo.

One trial run beforehand **does not count** either, because it still ran with personal settings.

## Check it without AI

You only need Python, no extra packages.

```
python scripts/score.py
python scripts/score.py --aligned
python scripts/shuffle.py
```

The first line gives the results table, the second the table with the right times, the third the shuffle test.

## Do it yourself

You need Python 3.10 or newer, ffmpeg, `pip install opencv-python numpy`, and the Codex CLI with a ChatGPT account.

1. `python scripts/download.py` gets the 90-second windows from Debat Direct, about 600 MB in total.
2. `python scripts/cut_clips.py` cuts the clips and makes the grids.
3. Move the `runs/` folder out of the way, or the script will skip everything.
4. `python scripts/run_astra.py C0_guess,C1_context,C1_forced,C2_blind` makes 44 model calls on your account.
5. `python scripts/score.py` does the count.

Your answers will differ from mine, because the model does not give the same answer every time.

| Setting | Value |
|---|---|
| Model | `gpt-6.3-astra` |
| Program | Codex CLI 0.177.3, `codex exec` |
| Reasoning effort | high |
| Web search | off |
| Personal settings and plugins | off (`--ignore-user-config`) |
| Working folder | empty, read-only |
| Date | 17 December 2026 |

In none of the 44 runs did the model use tools, the web or files. An overview of the logs is in `runs/run_log.csv`.

To choose clips yourself, use `transcribe.py` and `select_clips.py`.

## The source of the debate

Tweede Kamer, plenary debate "De ontstane politieke situatie", 17 November 2026, 17:02 to 00:55.

- Video: [Debat Direct](https://debatdirect.tweedekamer.nl), search by date and title.
- Text: [record of the meeting](https://www.tweedekamer.nl/kamerstukken/plenaire_verslagen/detail/2026-2027/25), in Dutch. I used the uncorrected version.

| Clip | Speaker | Time (Dutch time) |
|---|---|---|
| `klaver_a` | Jesse Klaver | 17:09:47 to 17:09:59 |
| `paternotte_a` | Jan Paternotte | 17:29:47 to 17:29:59 |
| `paternotte_b` | Jan Paternotte | 17:47:11 to 17:47:23 |
| `wilders_a` | Geert Wilders | 19:04:03 to 19:04:15 |
| `brekelmans_a` | Ruben Brekelmans | 21:03:31 to 21:03:43 |
| `brekelmans_b` | Ruben Brekelmans | 21:43:01 to 21:43:13 |
| `bontenbal_b` | Henri Bontenbal | 23:06:07 to 23:06:19 |
| `jetten_a` | Rob Jetten | 23:18:22 to 23:18:34 |
| `jetten_b` | Rob Jetten | 00:01:23 to 00:01:35 (18 Nov) |
| `yesilgoz_a` | Dilan Yeşilgöz | 00:25:50 to 00:26:02 (18 Nov) |
| `yesilgoz_b` | Dilan Yeşilgöz | 00:34:11 to 00:34:23 (18 Nov) |

The real text of each clip is in `data/clips.json`: `truth` is the text as used in the test, `truth_aligned` is the text that belongs exactly to the images, and `official_record` is the passage from the official record, with some text around it. The record is lightly edited, so it sometimes differs from the recording.

**Why there is no footage here.** The footage belongs to the Tweede Kamer. Get it yourself and read the [terms](https://www.tweedekamer.nl/sites/default/files/atoms/files/licentievoorwaarden_audiovisueel_materiaal_tweede_kamer.pdf) first (in Dutch). Among other things, they say that you name the source, do not use the footage commercially or distort it, and delete raw material within a month.

## What is where

| Path | Contents |
|---|---|
| `scripts/` | download, cut, call the model, count, shuffle test |
| `prompts/` | the literal Dutch prompts, with `{spreker}` (speaker) and `{partij}` (party) as placeholders, and an English translation |
| `data/clips.json` | times, real text and passage from the official record |
| `runs/` | the model's 44 answers; `warning` and `actually_said` (the text behind the first table) were added later |
| `results/` | `summary.json`, `scores.csv`, `judge.json`, and the count with the right times |

What was said, the model's answers, its `method_notes` and the prompts are still in Dutch, because they are the evidence. The notes of the AI judge are there in Dutch and in English.

## Video

[Ik liet AI liplezen bij Nederlandse politici. Dit maakte het ervan](https://youtu.be/-SIAD-ejZlQ) (I had AI lip-read Dutch politicians. This is what it made of it). The video is in Dutch, on the channel [Reasoning Trace](https://www.youtube.com/@reasoningtrace).

[I Let AI Read Lips in My Language. This Is What It Heard](https://youtu.be/PIsNM5G8PPU), the English version, on the channel [Reasoning Trace (English)](https://www.youtube.com/@ReasoningTraces).

## Licence

The code is under MIT, see `LICENSE`. The debate footage and the official record belong to the Tweede Kamer der Staten-Generaal and are not covered by it.

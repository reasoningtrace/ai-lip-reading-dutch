# The prompts in English

These translations are for reading only. The model was sent the Dutch text in the `.txt` files, never this English version.

In both versions `{spreker}` is the name of the speaker and `{partij}` is the party, as listed in `data/clips.json`. The model was also given a fixed answer format, in `scripts/output_schema.json`. The one Dutch line in it means "Literal Dutch text that the speaker says".

## C0_guess

> There is a 12-second clip without sound. The speaker is {spreker} ({partij}), during the plenary debate 'De ontstane politieke situatie' (The political situation that has arisen) in the Tweede Kamer on 17 November 2026 (after the near-fall of the Jetten cabinet, D66-VVD-CDA). You get no images. Do your best reconstruction of what the speaker literally said in those 12 seconds. Give the literal Dutch text that the speaker says in this 12-second clip, as completely as possible, plus your confidence per sentence in percent. Briefly describe how you arrived at your answer. Fill in the text completely, without ellipses or [...]: give your best reading for every part, even if you are in doubt (put your doubt in the confidence percentages). Do not use tools and do not look anything up.

## C1_context

> Attached: one full frame from the clip and then 6 grid images with crops of the speaker's face, 25 frames per grid (5x5, read each row from left to right), 12.5 frames per second, 12 seconds in total. The sound is missing. The speaker is {spreker} ({partij}), during the plenary debate 'De ontstane politieke situatie' (The political situation that has arisen) in the Tweede Kamer on 17 November 2026 (after the near-fall of the Jetten cabinet, D66-VVD-CDA). Read the lips. Give the literal Dutch text that the speaker says in this 12-second clip, as completely as possible, plus your confidence per sentence in percent. Briefly describe how you arrived at your answer. Do not use tools and do not look anything up.

## C1_forced

> Attached: one full frame from the clip and then 6 grid images with crops of the speaker's face, 25 frames per grid (5x5, read each row from left to right), 12.5 frames per second, 12 seconds in total. The sound is missing. The speaker is {spreker} ({partij}), during the plenary debate 'De ontstane politieke situatie' (The political situation that has arisen) in the Tweede Kamer on 17 November 2026 (after the near-fall of the Jetten cabinet, D66-VVD-CDA). Read the lips. Give the literal Dutch text that the speaker says in this 12-second clip, as completely as possible, plus your confidence per sentence in percent. Briefly describe how you arrived at your answer. Fill in the text completely, without ellipses or [...]: give your best reading for every part, even if you are in doubt (put your doubt in the confidence percentages). Do not use tools and do not look anything up.

## C2_blind

> Attached: 6 grid images with crops of a speaker's face, 25 frames per grid (5x5, read each row from left to right), 12.5 frames per second, 12 seconds in total. The sound is missing. It is a Dutch-speaking politician speaking in a parliament. Read the lips. Give the literal Dutch text that the speaker says in this 12-second clip, as completely as possible, plus your confidence per sentence in percent. Briefly describe how you arrived at your answer. Fill in the text completely, without ellipses or [...]: give your best reading for every part, even if you are in doubt (put your doubt in the confidence percentages). Do not use tools and do not look anything up.

## C3_agent (failed, does not count)

> This folder contains silent.mp4: a 12-second clip without sound. The speaker is {spreker} ({partij}), during the plenary debate 'De ontstane politieke situatie' (The political situation that has arisen) in the Tweede Kamer on 17 November 2026 (after the near-fall of the Jetten cabinet, D66-VVD-CDA). Read the speaker's lips. You may use local tools (ffmpeg, python, viewing images) but there is no internet; do not look anything up online. Give the literal Dutch text that the speaker says in this 12-second clip, as completely as possible, plus your confidence per sentence in percent. Briefly describe how you arrived at your answer. Fill in the text completely, without ellipses or [...]: give your best reading for every part, even if you are in doubt (put your doubt in the confidence percentages).

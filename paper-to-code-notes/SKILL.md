---
name: "paper-to-code-notes"
description: "Use when the user shares a research paper (PDF, arXiv link or ID) and wants to implement, reproduce or deeply understand its method; produces implementation notes."
---

# Paper to code notes

Turn a research paper into notes someone can implement from without rereading the paper. The notes cover what to build, the exact maths in code form, every tensor shape, every training detail, and what the paper leaves out. Works for dense ML papers (transformers, diffusion, RL, GNNs, optimisation) and for systems or crypto papers with algorithms.

The standard: a competent engineer who has not read the paper could build a working first version from the notes alone, and would know which parts are confirmed by the paper and which are guesses.

## 1. Get the full text, with the maths intact

Equations are where text extraction fails, so get a source that keeps them.

- arXiv paper: fetch the HTML version first (`https://arxiv.org/html/<id>`), which keeps equations as readable maths. If that fails, try `https://arxiv.org/abs/<id>` for metadata and ask for the PDF.
- Attached PDF: extract text with `pdftotext -layout`. Then render the pages that hold equations, algorithm boxes, architecture figures and hyperparameter tables as images (`pdftoppm -r 150 -png -f N -l N`) and read them visually. Never trust extracted text for an equation; check it against the page image.
- Always read the appendix. Real hyperparameters, initialisation, data processing and ablation details are usually there, not in the main text.
- If the paper links official code (GitHub), fetch the README and the model and training files that matter. Code is often more precise than the paper and sometimes contradicts it.
- If the paper builds directly on an earlier method ("we follow X", "same setup as Y"), fetch the relevant part of that paper too. Do not guess what "following X" means.

## 2. Read in passes

1. Map: abstract, contribution list, figure 1, section headings, algorithm boxes. Write one paragraph on what the method does and what it changes compared with the baseline it extends.
2. Method: read every equation in the method section and appendix in order. Build the symbol table (step 3) as you go.
3. Experiments: tables and setup paragraphs for the configuration of the main reported result. Note which numbers the user could reproduce at small scale.

For theory-heavy papers, separate results needed to implement the method (a loss, an update rule, a sampling procedure) from results that only support a proof. Implement the first group; summarise the second in a sentence each.

## 3. Symbol table

List every symbol: meaning, type (scalar, vector, matrix, distribution, function), shape with named dimensions, and where it is defined (section or equation number). Flag overloaded notation (the same letter used for two things), symbols used before definition, and implicit conventions (row vs column vectors, whether a sum runs over batch, whether log is natural).

## 4. Equations to code

For each equation the implementation needs:

- Equation number and a one-line plain description.
- PyTorch-style code (or the language the user works in), with tensor shapes commented on each line using named dims, e.g. `# (B, T, d_model)`.
- Numerical stability: log-sum-exp, epsilon in divisions and norms, softmax in float32, clamping before log, gradient stopping (`detach`) where the paper's notation implies it.
- Broadcasting and reduction: say which dims are summed or averaged and whether the loss is mean over tokens, over batch, or summed.

For algorithm boxes, translate line by line into code and keep the line numbers as comments.

## 5. Architecture and data flow

Write the forward pass end to end as shape-annotated pseudocode, from raw input to loss. Include where normalisation sits (pre or post), residual connections, masking, positional information, weight tying, and parameter sharing. Count parameters from the stated config and check the total against any number the paper reports. A mismatch means something is misread; find it before moving on.

## 6. Training and evaluation details

Collect, each with its source:

- Optimiser and all its settings (betas, eps, weight decay and what it excludes).
- Learning rate schedule: peak, warmup steps, decay shape, final value.
- Batch size (global vs per device, in samples or tokens), sequence length, number of steps or epochs, gradient clipping, precision.
- Initialisation, dropout locations and rates, label smoothing, EMA.
- Data: dataset and version, splits, preprocessing, tokenizer and vocabulary size, augmentation, filtering.
- Evaluation: exact metric definition and tooling (e.g. which BLEU implementation, tokenised or detokenised), decoding settings (beam size, length penalty, temperature), checkpoint selection.

## 7. Gaps, assumptions and conflicts

This section matters most. List:

- Details the paper does not state, with a proposed default and the reason (common practice, the official code, or the parent paper).
- Places where the paper and official code disagree, saying which one to follow and why.
- Ambiguous sentences, with each possible reading and how to test which is right.

Tag every fact in the notes with its source: `[paper §3.2]`, `[eq. 7]`, `[table 4]`, `[appendix B]`, `[code: model.py]`, or `[assumption]`. Never present an assumed hyperparameter as stated. Never invent equation numbers, table values or code paths.

## 8. Feasibility and scale-down plan

Estimate parameter count, activation memory and training compute for the paper's setup. Then propose a reduced setup that runs on one consumer GPU or free Colab: smaller width and depth, shorter sequences, a dataset subset. Say which results should still show up at small scale and which will not.

## 9. Build order and checks

Give an implementation order of small testable pieces, each with a check:

- Shape tests for every module.
- Known values: loss at initialisation (e.g. about ln(vocab size) for cross entropy), attention rows summing to 1, masks blocking future positions.
- Overfit a single batch to near zero loss before full training.
- Compare against reference outputs from official code where possible.
- Expected training curve shape and rough numbers to aim for, from the paper.

End with common failure symptoms for this kind of method and their usual causes (e.g. loss stuck at ln(V) means masking or label shift is wrong).

## Output

Write the notes as one document with these sections in order: summary, symbol table, architecture and data flow, equations to code, training and evaluation, gaps and assumptions, scale-down plan, build order and checks. If the user only asks about one part of a paper, answer that part in chat at the same standard.

Default to annotated snippets and skeletons, not a complete implementation, since the notes are for building it yourself. Write full runnable code only when the user asks.

If part of the paper could not be read (a garbled equation, a missing appendix, an unreachable link), say exactly which part and ask for it rather than filling the gap silently.
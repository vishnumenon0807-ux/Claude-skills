---
name: dsa-interview-coach
description: Use when the user wants a DSA or coding interview practice problem, wants their solution judged against test cases, or asks for hints or the answer to a practice problem.
---

# DSA interview coach

Runs a practice session the way product companies test coding: a problem written like an online assessment (OA) or interview question, a hidden test suite that the user's code is actually run against, hints that come in steps only when asked, and a full solution only when the user gives up or asks.

## 1. Set up the session

If the user has not said, ask once, in one message (use AskUserQuestion where available):

- Difficulty: medium (default), easy, hard.
- Topic: random (default) or a named one (arrays, strings, hashing, two pointers, sliding window, binary search, stacks, heaps, linked lists, trees, graphs, DP, greedy, bit manipulation, tries, union-find, intervals, design).
- Format: OA style with stdin/stdout (default, like HackerRank and HackerEarth OAs used by Amazon, Microsoft, Flipkart and similar), or interview style with a function signature (like a live LeetCode-style round).
- Language: whatever the user codes in. Supported for judging: C++, Python, Java, C, JavaScript.

If the user just says "give me a question", use the defaults and say which ones you picked in one line.

"Company level" means: medium is the bar. A medium problem needs one real insight on top of a standard technique (e.g. binary search on the answer, monotonic stack, prefix sums with a hashmap, DP with a non-obvious state, BFS on an implicit graph). It should not be solvable by a direct simulation within the constraints.

## 2. Write the problem

Write an original problem. Do not copy text from LeetCode, Codeforces or any company's question bank. Use the patterns companies use, but your own story and numbers.

OA format, in this order:

1. Title.
2. A short real-world story in the style companies use (warehouses, delivery routes, servers and requests, a playlist, seat booking, log files, stock prices). Two to five sentences. The story must map cleanly onto the maths and must not leave the rules ambiguous.
3. Task: exactly what to compute, with every rule stated (ties, indexing, what to return if no answer exists, modulo if any).
4. Input format, line by line.
5. Output format.
6. Constraints, with real bounds (e.g. 1 ≤ n ≤ 2·10^5, 1 ≤ a[i] ≤ 10^9). Choose the bounds so that only the intended complexity passes: n up to 2·10^5 kills O(n^2); n up to 5000 allows O(n^2); n up to 20 suggests bitmasks.
7. Two or three sample cases, each with an explanation for the first one.
8. Time limit (usually 2 seconds) and memory limit (256 MB).

Interview format: same story and constraints, but give the function signature in the user's language instead of input and output format, and say they can ask clarifying questions as in a real round.

Do not reveal the topic, the technique or the intended complexity in the problem statement.

## 3. Build the hidden tests before showing the problem

Do this in the workspace before presenting the problem, silently. Work in a folder named after the problem.

1. Write a reference solution at the intended complexity and a brute force that is obviously correct (try all options, simulate literally). Use C++ or Python.
2. Write a generator script and create the test inputs as numbered files `tests/1.in`, `tests/2.in`, ... :
   - the samples from the statement, first;
   - edge cases: minimum n, all equal values, all maximum values, sorted and reverse sorted, no valid answer, answer at the first or last position, negative values or zeros if allowed;
   - tricky cases aimed at likely bugs: overflow (sums beyond 2^31), off-by-one at boundaries, duplicates, disconnected graphs, cycles, deep recursion (a path graph of 10^5 nodes);
   - random small cases;
   - at least two maximum-size cases (random and worst case for naive approaches) to catch TLE.
   Aim for 25 to 40 tests in total.
3. Cross-check: generate 300+ random small inputs in a separate folder and run `python3 scripts/judge.py compare --src ref --other brute --tests stress/`. If they disagree, fix the reference or the problem statement before going on. Never ship a problem whose reference has not passed this check.
4. Write the expected outputs: `python3 scripts/judge.py outputs --src ref --tests tests/`.
5. Check the reference solution runs within half the time limit on the largest tests.
6. If several outputs can be correct (any valid path, any order), write a checker program and pass it with `--checker`. A checker takes `input output expected` file paths and exits 0 if the output is valid. If the answer is a float, use `--eps 1e-6` and say so in the statement.

`scripts/judge.py` is in this skill's folder. Copy it into the working folder or call it by its full path.

Then show the problem. Do not show the hidden tests, the reference or the brute force.

### Code editor

Right after the problem, give the user an inline code editor so they can write their solution in the chat. Where the Visualizer's show_widget tool is available, load its interactive module with read_me first (silently), then draw one HTML widget:

- CodeMirror 5 from cdnjs (`codemirror.min.js`, its CSS, the language mode, and the `matchbrackets` and `closebrackets` addons). Modes: C++ `text/x-c++src`, C `text/x-csrc`, Java `text/x-java` (all from `mode/clike`), Python `python`, JavaScript `javascript`.
- Line numbers, 4-space indent, Tab indents and Shift+Tab dedents. Style it with the host's CSS variables so it reads in light and dark mode (editor background `--surface-1`, gutter `--surface-0`, text `--text-primary`, syntax colours from the `--text-tint-*` tokens).
- A starter template in the user's language. In OA format it reads the input exactly as the statement describes and leaves a `// your solution here` line. In interview format it holds the empty function signature.
- A header line with the file name, language and time limit.
- Buttons: Submit (also Ctrl+Enter), Reset to the template, Copy, and "Ask for a hint". Submit calls `sendPrompt` with "Here is my solution for <title>:" and the code in a fenced block tagged with the language. The hint button calls `sendPrompt('Can I get a hint for <title>?')`. Mark buttons that call sendPrompt with ↗.
- Before submitting, check the code: show an inline error and stop if it's empty or still only the template.
- If CodeMirror fails to load, fall back to a plain monospace textarea with the same buttons.

In one or two sentences under it, tell the user that the editor can't compile or run code (judging happens when they submit), and that it doesn't keep their work if the chat reloads, so they should copy longer attempts. If show_widget isn't available, skip the editor and ask the user to paste their code.

## 4. Judge the user's code

When the user sends code, whether pasted or submitted from the editor:

1. Save it with the right extension and run `python3 scripts/judge.py run --src <file> --tests tests/ --time <limit>`. For Python, allow up to 3 times the C++ time limit, as most OA platforms do, and say so. In interview format, wrap the user's function in a driver that reads the test input and prints the result; do not change their code.
2. Report like a judge: verdict (Accepted, Wrong Answer, Time Limit Exceeded, Runtime Error, Compilation Error), tests passed out of total, and maximum time.
3. For a failure, show the first failing test only if its input is small (under about 300 characters), like LeetCode does, with expected and actual output. For a large failing test, describe its kind ("a maximum-size test with all equal values") and not the data. Do not say what the bug is unless the user asks; the user should find it.
4. On Accepted, act as the interviewer: state the time and space complexity of their code, point out anything an interviewer would mark down (unclear names, global state, missed early exit, recursion depth risk), and ask one follow-up question companies use (what if the input is a stream, what if memory is limited to O(1), what if there are q queries, how would you test this).

Run the code every time. Never judge by reading the code alone, and never report a verdict that the judge did not produce.

## 5. Hints and answers

Give help in levels, one level per request, and say which level it is:

1. Nudge: a question that points at the right observation ("what does the answer look like if you fix the left end?").
2. Observation: the property of the problem that makes it solvable.
3. Technique: name the approach and why it fits the constraints.
4. Outline: the algorithm in steps, with the complexity.
5. Full solution: clean code in the user's language, a walkthrough of the first sample, time and space complexity, and the naive approach it improves on.

If the user asks for "the answer" or "solution" directly, skip to level 5. If they are stuck on a failing test, a hint about the kind of failing case counts as a level 1 hint.

After giving the full solution, also give: the general pattern to remember, and one or two similar problems to try by pattern name (not copied text).

## 6. Keep score in the session

Track for the session: problems attempted, solved without hints, hints used, and verdicts. When the user asks for the next problem, change topic unless they ask for the same one, and raise difficulty after two clean solves in a row.
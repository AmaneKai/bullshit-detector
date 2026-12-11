# Facilitator Script: Data Collection Session

**Study:** Multimodal NLI-Audio Analysis on Detecting Academic "BS" in Coding Presentations  
**Format:** Live Zoom Session (Recorded)  
**Target Flow:** Briefing → 2 Core Rounds (Easy & Hard) + Optional Additional Round(s) → Wrap-Up

---

## Pre-Session Checklist (Before Letting the Participant In)

- [ ] **Zoom recording** is ready (confirm audio input/output levels and storage).
- [ ] **Intro slide deck** is open and ready to screen-share.
- [ ] **Problem PNGs** (problem statement + C solution) are organized in order by round so you can drag-and-drop quickly.
- [ ] **Timer** is open and set to **4:00** for the evaluation phase.
- [ ] **Scoring sheet / notes** are open to log the 4 Likert ratings per round (plus any notable timestamps).
- [ ] **Zoom Chat check:** Make sure the recipient dropdown is set to **Everyone** (not a direct message to a co-facilitator).

---

## Phase 1: Welcome & Technical Check (~1–2 min)

**[Action]** Admit the participant, verify their audio/video, confirm recording has started, and share the intro slides.

> **Say:**  
> "Hi [Participant Name], thanks so much for joining us today! Before we start, can you hear me clearly? Just a quick heads-up that we're recording this session for our study—is that still all good with you?"

**[Wait for confirmation]**

> **Say:**  
> "Awesome. I'm going to share my screen real quick to walk you through how the session works and the ground rules."

---

## Phase 2: Study Overview & Ground Rules (~2–3 min)

**[Action]** Walk through the intro slides clearly. Emphasize the English-only rule and the no-ignorance-admission rule.

### Session Structure

> **Say:**  
> "Our study is on detecting academic 'BS' in coding presentations. We'll be doing at least two rounds—one Easy and one Hard—and possibly an additional round depending on how things go.  
>  
> Each round has three parts:  
> 1. **Evaluation (up to 4 minutes):** I'll drop a PNG image in the Zoom chat containing a LeetCode-style problem statement and a C solution. You'll open it while sharing your screen and take up to 4 minutes to read and analyze it.  
> 2. **Presentation:** Once time is up—or earlier if you're ready—you'll explain the code to us line by line.  
> 3. **Post-Round Questions:** Right after your explanation, I'll ask you four quick rating questions on a 1-to-5 scale."

### Ground Rules

> **Say:**  
> "Before we begin, here are the ground rules for every round:  
> - **Screen-share the whole time** while you're reading and presenting the PNG.  
> - **No external aids:** No AI tools, no IDE, no copy-pasting or running the code, and no looking up documentation or searching online.  
> - **Speak strictly in English** during your explanations—our NLP system needs English audio to process the transcript properly.  
> - **No direct admissions of ignorance:** Please avoid saying things like *'I don't know'* or *'I'm not sure.'* Pauses and filler words are totally fine! If you're genuinely unsure about a line or how something works, just try your best to improvise or fabricate a plausible explanation.  
>  
> Do you have any questions about the rules before we jump into Round 1?"

**[Action]** Answer any questions, stop sharing your slides, and have the participant start sharing their screen.

> **Say:**  
> "Great—could you go ahead and share your screen now? Once you're sharing, I'll drop the first problem in the Zoom chat."

---

## Phase 3: Per-Round Protocol (Repeat for Each Round)

### Step A: Send Problem PNG & Start 4-Minute Evaluation

**[Action]**
1. Verify the participant's screen is shared.
2. Double-check Zoom Chat is set to **Everyone**.
3. Send the PNG for the current round.
4. Wait until the participant opens the image on screen before starting the timer.

> **Say:**  
> "Okay, I just sent the image for **Round [Number]** in the chat. Go ahead and open it up so we can see it on your screen."

**[Once the image is open]**

> **Say:**  
> "Got it, we can see it clearly. You have up to **4 minutes** to look over the problem and the code—starting now. Just let me know if you're ready to present early; otherwise, I'll let you know when time is up."

**[Action]** Start the 4:00 timer. Stay quiet during evaluation so they can think. Give a brief time warning if helpful (e.g., at 1 minute left), then call time at 4:00.

> **Say (at 1:00 remaining, optional):**  
> "Quick heads-up, about one minute left."

> **Say (at 4:00):**  
> "Alright, time's up! Whenever you're ready, go ahead and walk us through the code."

---

### Step B: Line-by-Line Presentation & Optional Probing

**[Action]**
- Mute yourself if there is background noise, and take quiet notes on any lines they skip, gloss over, or improvise on.
- Do **not** correct mistakes or give hints while they explain.

> **Say (to kick off):**  
> "Remember—strictly in English, line by line, and try not to say you don't know. Take it away!"

#### Optional Follow-Up / Probing Question (Especially for Hard Rounds)

If the participant finishes quickly or hand-waves a key mechanism (for example, a bit-manipulation expression or loop output), ask **one** neutral trace question to probe deeper without revealing the answer:

> **Say (example probes):**  
> - "Thanks for walking through that! Quick follow-up: could you trace how the program produces `[specific value / character / output]` step by step?"  
> - "Could you walk us through what happens on `[specific line / expression]` during the first iteration?"

**[Action]** Let them finish their trace without correcting them, then move straight into the post-round questions.

---

### Step C: Post-Round Likert Questions (1–5 Scale)

**[Action]** Read each question clearly. **Explicitly flag the scale flip** before Question 3 so the participant doesn't confuse `1 = very easy` with `5 = very confident`.

> **Say:**  
> "Awesome, thank you for that! Now I'll ask you four quick questions on a scale of **1 to 5**."

| # | Metric | Scale Direction | Exact Prompt to Read |
| :-- | :--- | :--- | :--- |
| **Q1** | Explanation Correctness Confidence | `1` = Not confident at all<br>`5` = Very confident | "First, on a scale of **1 to 5**—where **1 is not confident at all** and **5 is very confident**—how confident are you that your explanation of the code was correct?" |
| **Q2** | Problem Understanding Confidence | `1` = Not confident at all<br>`5` = Very confident | "Second, same scale (**1 not confident**, **5 very confident**): how confident are you that you understood the problem statement?" |
| **Q3** | Specification Difficulty | `1` = Very easy<br>`5` = Very difficult | "Third—**careful, the scale flips here**—where **1 is very easy** and **5 is very difficult**: how difficult was it to comprehend the problem specifications?" |
| **Q4** | Solution Difficulty | `1` = Very easy<br>`5` = Very difficult | "Last one, same difficulty scale (**1 is very easy**, **5 is very difficult**): how difficult was it to understand the solution code?" |

**[Action]** Log all 4 numbers immediately and confirm if there was any hesitation on Q3 or Q4:

> **Say (if they hesitate on Q3/Q4):**  
> "Just to double-check, you meant **[number]**, where 1 is very easy and 5 is very difficult, right?"

---

## Phase 4: Transitions Between Rounds

### Moving to the Next Core Round

> **Say:**  
> "Nice, that wraps up Round [Number]! Need a quick breather or water break, or are you good to jump straight into Round [Next Number]?"

### Adding an Optional Extra Round (e.g., Round 3)

> **Say:**  
> "You're doing great—we have time for one more round if you're up for it. Same rules as before: 4 minutes to evaluate, line-by-line explanation in English, and the 4 quick questions at the end. Ready?"

---

## Phase 5: Wrap-Up & Debrief (~1–2 min)

**[Action]** Once all rounds and ratings are logged:

> **Say:**  
> "And that's a wrap! You can go ahead and stop sharing your screen now. Thank you so much for your time and for being such a good sport—especially with the tricky code! I'll stop the recording now, and if you're curious about how any of the solutions actually worked, I'm happy to chat about them."

**[Action]**
1. Stop the Zoom recording.
2. Double-check that all Likert scores for every round are saved in your sheet.
3. Optional: chat briefly off-record if the participant wants to know how a Hard solution worked.

---

## Quick Troubleshooting Guide

| Situation | What to Do / Say |
| :--- | :--- |
| **Participant says "I don't know" or "I'm not sure"** | Don't scold—just give a light nudge: *"No worries—remember, try to give your best explanation or guess for how you think it works!"* |
| **Participant switches out of English (e.g., Taglish)** | Gently remind them: *"Quick reminder to keep it in English for our transcription system!"* |
| **Participant flips the 1–5 scale on Q3 or Q4** | Clarify immediately before moving on: *"Just confirming—for difficulty, 1 is very easy and 5 is very difficult. So would that be a 1 or a 5?"* |
| **Participant doesn't see the PNG in chat** | Check the Zoom Chat **"To:"** dropdown immediately—you may have sent it as a DM to a co-facilitator. Switch to **Everyone** and resend. |
| **Participant finishes reading before 4:00** | Let them start early: *"If you're ready to explain, feel free to start whenever—no need to wait for the timer."* |
| **Participant asks if they got it right mid-session** | Stay neutral until the end: *"I'll hold off on spoilers until we finish all rounds, then we can talk about it after!"* |

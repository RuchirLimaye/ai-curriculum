# Quest 01: Choosing AI Projects (Technical & Business Diligence)

> **Chapter:** AI Strategy & System Design · **XP:** 100 · **Time:** ~2 hours

---

## 1. 🎯 The Hook: The 99%-Accurate Model Nobody Uses

Most failed AI projects don't fail because PyTorch crashed—they fail because teams built an impressive model for a problem that didn't move a business KPI, lacked clean data, or should have been bought as a SaaS API in 10 minutes.

---

## 2. 🧭 Dual Diligence Framework

Every AI project must pass **both** gates before engineering starts:

1. **Technical Diligence:**
   - Is the task feasible? (Passes the ~1-second $A \to B$ rule or has a proven LLM/RAG workflow?)
   - Do we have **data** (quantity, quality, legal rights, label consistency)?
   - What is the **acceptable error rate**? (95% accuracy is great for ad targeting, fatal for autonomous braking.)
2. **Business Diligence:**
   - Which **north-star KPI** moves (revenue, cost saved, cycle time, defect rate)?
   - **Workflow integration:** Where does the prediction show up in the user's existing tool?
   - **Build vs. Buy:** Commodity tasks (OCR, transcription, generic translation) $\to$ **Buy / API**. Differentiated core IP on proprietary data $\to$ **Build**.

---

## 3. 💥 Break It!

1. **Vanity Metric Trap:** Optimizing F1-score from `0.91` to `0.93` takes 3 months, while fixing a broken checkout button doubles conversion in 1 day.
2. **Wrong Error Tolerance:** Deploying a 90%-accurate medical triage bot without a human fallback.

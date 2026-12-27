# Workflow example se samjho (Faiz ke liye)

Example: match score galat dikh raha hai, code fix karke GitHub push kiya.

1. **CI start** — GitHub Actions khud unit test chalata hai.
2. **Test fail** — pipeline wahi rukti hai, galat code aage nahi jaata.
3. **Test pass** — Docker image banti hai, container chala ke `/health`,
   `/api/matches`, `/metrics` smoke test hota hai.
4. **Merge** — sab green ho tab main branch mein merge.
5. **Deploy** — CD manual hai; pehle staging, phir production choose karte ho.
   Real server secrets na hon to workflow deploy nahi karta (safe default).
6. **Live traffic** — user Nginx (8080) par aata hai, Nginx app (8000) ko
   bhejta hai. App band ho to healthcheck fail dikhega.
7. **Monitoring** — Prometheus har 15 sec `/metrics` check karta hai.
   App down ya error zyada ho to alert rule fire hota hai.
8. **Rollback** — naya version kharab nikle to purana commit checkout karke
   `scripts/rollback.sh <commit>` se wapas purana version live.

Interview line: "Maine live-score API ko DevOps workflow ke saath banaya —
CI mein test/build/smoke, Compose mein app+Nginx+Prometheus, manual CD aur
rollback. Ye learning project hai, production nahi; database/auth next step hai."

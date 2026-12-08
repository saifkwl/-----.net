# START HERE — owner guide (Roman Urdu)

Ye repo **فني-تكييف-الكويت.net** ki Arabic AC-repair site hai (Kuwait). Har nayi Claude chat sab kuch `state/` files se
samajhti hai — chat history ki zaroorat nahi.

## Har nayi chat mein kya likhna hai
- Sirf: **"continue"** → Claude `state/STATUS.md` ka "Next up" karega (research → pages → QA → review → PR → merge).
- Ya: **"run prompts/02-build-site.md"** (poora build prompt).
- Short prompt: `prompts/03-continue.md` copy-paste kar dein.

## Aap ke jawab chahiye (jab tak jawab nahi, site par ye baatein NAHI likhi jayengi)
1. Free check-up / visit fee? 2. Same-day visit? 3. Warranty? 4. Original parts? 5. Kaam se pehle price batate hain?
6. Washing machine / fridge repair karte hain? 7. Kaun se AC brands? 8. Pakistani/Indian technician pages chahiye?
9. Business ka naam (agar domain se alag ho)? 10. Email (optional)?
Jawab `site.config.yaml` mein `process_claims` → "yes" likh kar ya Claude ko chat mein bata dein.

## Launch se pehle zaroori
- **Images:** abhi Adobe Stock ki *preview* files hain. Launch se pehle license lein (IDs `state/image-catalog.md` mein)
  ya apni real photos dein.
- Privacy policy aur terms page ek dafa parh lein.
- Cloudflare Pages setup: `playbook/cloudflare-setup.md`.
- Phir Claude ko kahein: "launch karo" → `launch_mode: live` + release checklist.

## Kahan kya hai
- `site.config.yaml` — phone 9808 2881, 24 ghante, home visit, areas, design.
- `state/STATUS.md` — kya ho gaya, kya baqi hai, blockers.
- `state/page-registry.csv` — saare 59 pages ki list (19 built).
- `state/keyword-map.csv` — har keyword ka faisla (kis page par, ya kyun nahi).

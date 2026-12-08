# /services/inverter-ac-repair/ — research note (2026-12-08)
- Inverter board converts fixed supply to variable power → compressor runs at variable speed instead of on/off cycling (ACDirect guide: https://acdirect.com/blogs/learn/inverter-air-conditioner-repair-and-problems ; https://acdirect.com/blogs/learn/inverter-board-failure).
- Weak points: inverter/control board (IPM module), compressor drive circuit, sensors. Board symptoms: drive or communication error code, dead outdoor unit, fan runs but compressor never starts, compressor won't ramp up; same symptoms can come from wiring/power → rule out first (same source).
- Midea PC 04 = inverter compressor drive error → check IPM, replace IPM board/outdoor PCB if faulty: https://www.midea.es/wp-content/uploads/2020/04/PC04_DOM.pdf ; LG flowchart checks compressor winding + insulation resistance before blaming the board (LG Multi V manual, manualslib).
- Codes differ by brand → no generic code list.
- Refrigerant per label (T11); low gas = leak (T10).

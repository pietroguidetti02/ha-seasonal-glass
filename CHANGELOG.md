# Changelog

## 0.3.0
- **Motion levels**: full, **light** (new) or still. Light turns snow into dots that fade in and out, keeps the lights still, halves falling things and runs at about 15 fps.
- **Automatic now adapts to the device**: besides honoring "reduce motion", it counts the frames actually drawn and steps down (full → light → still) on devices that can't keep up. Pick *Full* in Configure → General → Animations if you never want this.
- **Per-device choice**: a menu in the calendar card sets the level for that browser or app only, no admin rights needed.
- **Kiosk pages** can set their own level: `window.seasonalGlass = { modo: 'dark', movimento: 'leggero' }`. `?movimento=` in the URL tries a level.
- Custom effects receive the level in `ctx.movimento`.
- Your saved setting is kept: *Always* is now called *Full*, *Never* is *Still*, *Follow the device* is *Automatic*.

## 0.2.2
- **Summary after changing the dates** (Configure → Period dates): the next 12 months with month names, and the days left without decorations, before you save (#1).
- **Normal days between two decorations** can now be 0: a decoration starts right away even when it directly follows another one.
- **Fix**: the forms reject days that don't exist (e.g. `02-30`, `11-31`), which were silently treated as the 28th.

## 0.2.1
- **Security**: the settings endpoint is now `/api/seasonal_glass/impostazioni` and requires authentication (it contains your personal days). The plugin reads it through `hass.callApi`; pages outside the HA frontend fall back to the automatic calendar.
- **Fix**: names and icons in the calendar card are escaped (no markup from options or YAML).
- **Fix**: the midnight update of the period sensor ran outside the event loop, so the period-change notification never fired.
- **Fix**: the calendar entity no longer recomputes the whole year on every state write ("took 0.5 seconds" warning).
- README: install from the HACS default search first.

## 0.2.0
- **New periods**: New Year's Eve 🎆 (Dec 31 – Jan 1, small fireworks at the top of the screen) and Valentine's Day 💘 (Feb 12–14, falling hearts). Short periods use `"senza_pausa": true`: they interrupt the current period without "normal" buffer days.
- **Personal days** (Configure → Personal days): birthdays and anniversaries, one per line `MM-DD Name emoji #color`. Confetti and your color on that day.
- **Calendar entity** `calendar.seasonal_glass`: every period of the year in the HA Calendar panel and usable in calendar triggers.
- **Sensor attributes**: `fine`, `prossimo`, `prossimo_id`, `prossimo_icona`, `prossimo_inizio`, `giorni_al_prossimo`.
- **Service `seasonal_glass.anteprima`**: show a period on every device for N minutes (0 = cancel).
- Animations now **follow the device's "reduce motion" setting by default** (Configure → General → Animations to change it).
- Animations also pause when the page is hidden.
- New periods start enabled even if you had already picked the active periods (only what you switched off stays off).
- Fix: Feb 29 dates in non-leap years now fall on Feb 28 in the frontend too (same as the sensor).
- Test that the JS and Python calendars match day by day (runs in GitHub Actions).

## 0.1.4
- Sensor `sensor.seasonal_glass_periodo` with an HA notification when the decoration changes.
- Halloween: half-moon cobweb on the right; Christmas: baubles on the sides.

## 0.1.3 and earlier
- First public releases: 8 periods, light/dark, Configure menu (general, dates, colors), calendar card, kiosk support.

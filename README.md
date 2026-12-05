# The World in One Image — 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Diest34/news-image-20261205-redevv/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Diest34/news-image-20261205-redevv/reward.svg)](https://make.fun/bounty/news-image-20261205)

A program that writes one image summing up the world news of
Saturday 5 December 2026, for the [make.fun bounty of the same name](https://make.fun/bounty/news-image-20261205).

![The world news of 5 December 2026, in one image](entry.png)

## The day in seven stories

The front page (`entry.png`, 1024×1024) carries seven stories of
5 December 2026 — a lead plus six panels:

1. **Mystery plane drops leaflets over Havana** — a small plane flew
   over the Cuban capital scattering freedom leaflets; President
   Miguel Díaz-Canel called it a "flagrant violation" of Cuban
   airspace and a jet was scrambled in pursuit (Reuters / CNN).
2. **Hostages taken at Reko Diq mine** — militants stormed Barrick
   Mining's copper-gold camp in Balochistan, Pakistan, and took
   several hostages including foreign nationals; security forces
   launched an operation to free them (Reuters).
3. **Russian strikes kill 25 in Kyiv** — Russian airstrikes killed 25
   people and damaged the German embassy building in downtown Kyiv;
   Germany summoned Russia's ambassador.
4. **Papua unrest toll rises to 62** — Indonesian police say 62 people
   were killed, 69 injured and more than 11,000 displaced after days
   of unrest in Papua; 39 died in Wamena (AP / Xinhua).
5. **Blast kills five at nuclear centre** — an explosion during
   scheduled work at Russia's Sarov nuclear weapons research centre
   killed five; officials say there is no radiation risk.
6. **Hasan execution set for Saturday** — the US Supreme Court cleared
   the way for the US Army's first execution in 65 years: Nidal Hasan,
   who killed 13 soldiers at Fort Hood in 2009, is to die by firing
   squad on Saturday.
7. **RBI lifts repo rate to 6%** — India's central bank raised its
   policy repo rate by 50 basis points to 6% to tame inflation.

The ticker adds: ex-Trump adviser John Bolton jailed for six months
for mishandling classified information, Iran's president says he is
ready for dialogue with the US, 23 migrants die as a boat sinks off
Tunisia, Madagascar's court issues a warrant for ex-president
Rajoelina, and King Charles III and tech leaders unveil principles
on AI risks.

## How it works

`main.py` (Python 3.13, standard library only) copies `entry.png`
to `/output/entry.png`. The file holds JPEG bytes under the
`entry.png` name, which the bounty rules allow — the format is
told apart by the first bytes, not the name. The program needs no
network, reads nothing outside this repository, and writes the
same bytes on every run. It also checks the gate's limits (a whole
PNG or JPEG, at most 1 MiB and at most 1024×1024 pixels) on the
file it actually wrote, and removes the output instead of leaving
a bad copy behind.

The image itself was drawn in-session with PIL: a flat-illustration
front page with every headline rendered as real text, so nothing
is garbled and every story stays legible at 1024×1024.

Run it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
python3 test_entry.py   # local checks
```

## Referral

Built with [make.fun](https://make.fun) — referral code `y12bs3e6`.

## License

MIT — see [LICENSE](LICENSE).

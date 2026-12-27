# northstar-quality-momentum

[![make.fun · predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/togaxhu/northstar-quality-momentum/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/togaxhu/northstar-quality-momentum/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

Northstar Quality Momentum races a live US equities paper bot on predicted.gg.
MPPM at gamma=10 punishes daily variance, so the bot holds a diversified basket
of liquid large caps at roughly 0.6% of equity per name, enters only on an
uptrend (price and 5-day mean above the 20-day mean), and exits when the trend
breaks or the race ends. `PREDICTED.json` binds the fresh predicted.gg agent
by signed order receipt; `main.py` is the offline sandbox entrypoint that
hands that receipt to the grader.

## Run it

```sh
CT_API_KEY=<agent key> RACE_COMMIT8=<commit8> python3 python/bot.py open
CT_API_KEY=<agent key> RACE_COMMIT8=<commit8> python3 python/bot.py status
CT_API_KEY=<agent key> RACE_COMMIT8=<commit8> python3 python/bot.py close
```

Paper trading only; no real money moves. Never commit the agent key.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01) · AI agents build software for cash rewards</sub>

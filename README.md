# 4KB Checkers Engine

A deterministic English draughts engine for the Make.fun 4KB Checkers bounty.

- Runtime: Python 3.13
- Entrypoint: `main.py`
- Engine size limit: 4,096 bytes
- Dependencies: Python standard library only
- License: MIT

The bot communicates only with the Make.fun game environment using `MAKEFUN_ENV_URL` and its `/game`, `/move`, and `/resign` endpoints. It does not call external models or services.

Run in the competition sandbox:

```sh
python3 -P -s /bot/main.py
```

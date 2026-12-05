# Contributing

This is a one-person hobby project, and you are welcome to take it apart.

## Make your own version

The [MIT licence](../LICENSE) lets you clone or fork the repo and change anything in your copy. Add countries, swap
the president, start a different war. You do not need to ask. Keep the licence file and the credits with it, and that
is all.

Read the [build guide](../docs/development/build-guide.md) before you start. In short: almost everything under
`Perang2029/` is generated. Change the data in `data/scenarios/` or a generator in `tools/`, then run

```powershell
tools\.venv\Scripts\python.exe tools\p29\build_all.py
```

If you edit a generated file by hand, the next build overwrites it and your change is lost.

## Report a bug

Open an issue and pick **Bug report**. These help the most:

* the start you used (2026 or 2029) and whether the AI was playing or you were
* the in-game date when it went wrong
* the lines from `Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log` around that moment
* a screenshot, if it is something you can see

A long `error.log` is normal for a mod this size. The lines written around the time of the problem tell me much more
than the length of the file.

## Pull requests

Small fixes are welcome: a wrong name, a broken event, a typo in the Indonesian text. For anything bigger, open an
issue first so we can talk before you spend a weekend on it. I may turn down changes that pull the mod in a direction
I do not want to go. That is what forks are for.

Before you open one:

1. Run `build_all.py`. It has to end with `QA PASS` and `TOTAL PROBLEMS: 0`.
2. Commit the generated files in the same commit as the generator change that produced them.
3. Write the commit message the way you would explain the change to a friend: what changed, and why.

Keep these out of every commit:

* your own president photo (`president/` is ignored, so leave it that way)
* `tools/game-folder.txt`
* anything in `reports/` other than `reports/validation/`

## Talking about the war

The mod puts real countries into a war that never happened. Talking about the game is fine. Bringing real-world
hatred into it is not: no slurs against any nation, people or religion, no cheering for real violence, and no fights
about current politics in the issues. The [code of conduct](CODE_OF_CONDUCT.md) has the full rules.

Terima kasih.

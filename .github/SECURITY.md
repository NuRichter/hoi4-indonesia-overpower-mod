# Security

The mod itself is game script. It runs inside Hearts of Iron IV and cannot touch the rest of your PC.

The tools can. The launchers run Python, change HOI4's settings file, ask Windows to run `hoi4.exe` on your fastest
GPU and switch on Game Mode. All of that is per user, a backup is written first, and
`tools\p29\pc_tune.py --revert` undoes it.

## Reporting a problem

If you find something in the tools or launchers that could harm someone's PC or leak their data, please do not open a
public issue. Report it privately instead: open the **Security** tab of this repository and choose
**Report a vulnerability**. Only the maintainer sees it. I will reply as soon as I can.

## Supported versions

Only the latest release gets fixes.
